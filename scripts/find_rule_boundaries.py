"""Find, for each gate rule, a pair of nearly identical plans on either side of its limit.

For every plan this varies one input at a time and records which rules fire. When a rule fires at one
value and not at a neighbouring one, numeric inputs are bisected to a narrow bracket. The result,
tests/data/rule_boundaries.json, is what tests/test_rule_boundaries.py replays, so a rule that is
removed, loosened or tightened by more than the bracket makes a test fail.

The file records what the engine does, not what is physically right. Regenerate it only after an
intended rule change, and read the diff: every changed line is a limit that moved.

    uv run python scripts/find_rule_boundaries.py
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_boundary_lib as lib  # noqa: E402

ROOT = lib.ROOT
OUT = ROOT / "tests" / "data" / "rule_boundaries.json"
FACTORS = (0.02, 0.1, 0.25, 0.5, 0.75, 1.0, 1.35, 2.0, 4.0, 10.0, 40.0)
BRACKET = 0.02


def _candidates(value: Any, path: str) -> list[Any]:
    options = lib.enum_options(path)
    if options:
        return [value, *[o for o in options if o != value]]
    if isinstance(value, bool):
        return [value, not value]
    if isinstance(value, int):
        return sorted({value, 0, 1, 2, 4, *[round(value * f) for f in FACTORS]})
    if isinstance(value, float):
        return sorted({value, 0.0, *[value * f for f in FACTORS]})
    return [value]


def _scan(task: tuple[str, list[str]]) -> dict[str, dict[str, Any]]:
    rel, paths = task
    base = lib.full_plan(rel)
    found: dict[str, dict[str, Any]] = {}
    for path in paths:
        value = lib.get(base, path)
        results = []
        for cand in _candidates(value, path):
            fired = lib.fired_rules(rel, {path: cand}, base)
            if fired is not None:
                results.append((cand, fired))
        numeric = isinstance(value, (int, float)) and not isinstance(value, bool)
        pairs = (
            list(zip(results, results[1:], strict=False))
            if numeric
            else [(results[0], r) for r in results[1:]]
        )
        for (a, fa), (b, fb) in pairs:
            for rule in fa ^ fb:
                ok, bad = (b, a) if rule in fa else (a, b)
                if numeric:
                    ok, bad = _bisect(rel, base, path, rule, ok, bad)
                    width = abs(ok - bad) / max(abs(ok), abs(bad), 1e-9)
                else:
                    width = 2.0
                row = {"rule": rule, "plan": rel, "input": path, "passes": ok, "fails": bad, "w": width}
                if rule not in found or width < found[rule]["w"]:
                    found[rule] = row
    return found


def _bisect(rel: str, base: Any, path: str, rule: str, ok: Any, bad: Any) -> tuple[Any, Any]:
    is_int = isinstance(ok, int) and isinstance(bad, int)
    for _ in range(14):
        if abs(ok - bad) <= (1 if is_int else BRACKET * max(abs(ok), abs(bad))):
            break
        mid = (ok + bad) // 2 if is_int else round((ok + bad) / 2, 6)
        fired = lib.fired_rules(rel, {path: mid}, base)
        if fired is None:
            break
        ok, bad = (ok, mid) if rule in fired else (mid, bad)
    return ok, bad


def main() -> None:
    tasks = []  # a few inputs of one plan each, so that no single plan holds up the rest
    for file in lib.plan_files():
        rel = str(file.relative_to(ROOT))
        paths = lib.scalar_paths(lib.full_plan(rel))
        tasks += [(rel, paths[i : i + 8]) for i in range(0, len(paths), 8)]
    best: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=14) as pool:
        for found in pool.map(_scan, tasks):
            for rule, row in found.items():
                if rule not in best or row["w"] < best[rule]["w"]:
                    best[rule] = row
    all_rules = lib.all_rules()
    rows = [{k: v for k, v in best[r].items() if k != "w"} for r in sorted(best)]
    missing = sorted(set(all_rules) - set(best))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"boundaries": rows, "uncovered": missing}, indent=1) + "\n")
    print(f"{len(rows)} of {len(all_rules)} rules have a boundary pair; uncovered:")
    for r in missing:
        print("  ", r)


if __name__ == "__main__":
    main()
