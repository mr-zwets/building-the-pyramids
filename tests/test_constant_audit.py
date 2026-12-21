"""Guard for scripts/constant_sensitivity_audit.py (see docs/contested-constants.md).

When an engine edit renames or deletes a contested literal, or an evidence/engine-constants.yaml field, this
test fails so that the CONTESTED list and docs/contested-constants.md are updated in the same change.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from pyramids.core.loaders import load_primitives

ROOT = Path(__file__).resolve().parents[1]


def _load_audit() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "constant_sensitivity_audit", ROOT / "scripts" / "constant_sensitivity_audit.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_contested_constants_resolve_to_engine_source() -> None:
    audit = _load_audit()
    audit._LITERALS.clear()
    for mod_name in audit.DEFAULT_MODULES:
        __import__(mod_name)
        path = sys.modules[mod_name].__file__
        assert path is not None
        audit._LITERALS.extend(audit._collect_literals(mod_name, Path(path).read_bytes()))
    audit._LITERALS.extend(audit._engine_literals(load_primitives()))
    groups = audit._resolve_groups()  # raises SystemExit naming the missing literal or engine field
    assert len(groups) == len(audit.CONTESTED)
    assert all(idxs for _, idxs in groups)


def test_multi_mutation_is_column_safe() -> None:
    audit = _load_audit()
    src = b"x = 0.85 if a else 0.82\n"
    lits = audit._collect_literals("m", src)
    out = audit._multi_mutated_source(src, [(lits[0], 0.5), (lits[1], 0.25)])
    assert out == b"x = 0.5 if a else 0.25\n"


def _load_rule_audit() -> ModuleType:
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(
        "rule_ablation_audit", ROOT / "scripts" / "rule_ablation_audit.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rule_ablation_instrumentation_roundtrip() -> None:
    audit = _load_rule_audit()
    src = b"def f(x):\n    g1_violations = []\n    if x > 1:\n        g1_violations.append(\n            'too big'\n        )\n    return g1_violations\n"
    sites = audit._rule_sites("m", src)
    assert len(sites) == 1 and sites[0]["condition"] == "x > 1"
    ns: dict[str, object] = {}
    exec(compile(audit._variant(src, list(enumerate(sites)), set()), "m", "exec"), ns)
    audit._FIRED.clear()
    fired = audit._FIRED
    assert ns["f"](2) == ["too big"]  # type: ignore[operator]
    assert fired == {0}
    ns2: dict[str, object] = {}
    exec(compile(audit._variant(src, list(enumerate(sites)), {0}), "m", "exec"), ns2)
    assert ns2["f"](2) == []  # type: ignore[operator]


def test_engine_constants_are_all_audited() -> None:
    """Every field of evidence/engine-constants.yaml is in exactly one CONTESTED group."""
    audit = _load_audit()
    fields = set(type(load_primitives().engine).model_fields)
    audited = [code for _, members in audit.CONTESTED for mod, code, _ in members if mod == audit.ENGINE]
    assert sorted(audited) == sorted(fields)
