"""Guard for scripts/constant_sensitivity_audit.py (see docs/contested-constants.md).

When an engine edit renames, moves into primitives.yaml, or deletes a contested literal, this test fails
so that the CONTESTED list and docs/contested-constants.md are updated in the same change.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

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
    groups = audit._resolve_groups()  # raises SystemExit naming the missing literal
    assert len(groups) == len(audit.CONTESTED)
    assert all(idxs for _, idxs in groups)


def test_multi_mutation_is_column_safe() -> None:
    audit = _load_audit()
    src = b"x = 0.85 if a else 0.82\n"
    lits = audit._collect_literals("m", src)
    out = audit._multi_mutated_source(src, [(lits[0], 0.5), (lits[1], 0.25)])
    assert out == b"x = 0.5 if a else 0.25\n"
