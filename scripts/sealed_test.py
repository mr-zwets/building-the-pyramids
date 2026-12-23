"""The sealed test: predict once with the frozen engine, then compare once.

Written before the data were opened. The limits come from docs/preregistered-validation.md, the added
tests from docs/ai-workflow/blind-test-predictions-draft.md, the file formats from
docs/ai-workflow/sealed-test/README.md.

    uv run python scripts/sealed_test.py frozen
    uv run python scripts/sealed_test.py predict INPUTS.json PREDICTIONS.json
    uv run python scripts/sealed_test.py compare PREDICTIONS.json RESULTS.json SEALS.json
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan

FREEZE = repo_root() / "docs" / "ai-workflow" / "sealed-test" / "freeze.json"
BANDS = ((1, 50), (51, 140), (141, 210))
FIXED_GUESS_YEARS = 16.5
MISSING = "NOT_IN_DATASET"
ROCK_CORE_TOP_M = 12.0  # highest estimate in docs/sites/giza-khufu.md
# What his time covers -> which of our times it is compared with
OUR_TIMES = {
    "stacking": ("stacking_years",),
    "stacking_and_filling": ("with_filling_years",),
    "whole_layers": ("with_filling_years",),
    "unclear": ("stacking_years", "with_filling_years"),
}
Json = dict[str, Any]


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo_root(), check=True, capture_output=True, text=True
    ).stdout.strip()


def changed_since_freeze() -> list[str]:
    """Frozen paths whose committed or working content differs from the freeze."""
    frozen: dict[str, str] = json.loads(FREEZE.read_text())["git_objects"]
    return [
        path
        for path, sha in frozen.items()
        if _git("rev-parse", f"HEAD:{path}") != sha or _git("status", "--porcelain", "--", path)
    ]


def ranks(values: list[float]) -> list[float]:
    """Ranks from low to high; equal values share the average rank."""
    return [sum(o < v for o in values) + (sum(o == v for o in values) + 1) / 2 for v in values]


def spearman(a: list[float], b: list[float]) -> float:
    """Rank correlation; 0 if one side has no order at all."""
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    spread = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=True)) / spread if spread else 0.0


def _verdict(passed: bool, detail: Any) -> Json:
    return {"result": "PASS" if passed else "FAIL", "detail": detail}


def _pairs(ours: Json, his: Json, key: str) -> list[tuple[str, Json, Json]]:
    theirs = {c["name"]: c for c in his["configurations"] if c.get(key) is not None}
    known = {c["name"]: c for c in ours["configurations"]}
    if lost := sorted(set(theirs) - set(known)):
        raise ValueError(f"no prediction for {lost}")
    return [(name, known[name], c) for name, c in theirs.items()]


def _speed_tests(ours: Json, his: Json) -> dict[str, Json]:
    rows = _pairs(ours, his, "band_rates")
    if not rows:
        return {k: {"result": MISSING} for k in ("U1", "U1b")}
    u1, u1b, detail = True, True, {}
    for name, we, he in rows:
        a, b = we["band_rates"], he["band_rates"]
        rho, mine, theirs = spearman(a, b), a[2] / a[0], b[2] / b[0]
        u1 &= rho >= 0.85 and abs(mine / theirs - 1.0) <= 0.30
        u1b &= abs(mine - theirs) < abs(1.0 - theirs)
        detail[name] = {"rho": round(rho, 3), "our_ratio": round(mine, 3), "his_ratio": round(theirs, 3)}
    return {"U1": _verdict(u1, detail), "U1b": _verdict(u1b, detail)}


def _time_tests(ours: Json, his: Json) -> dict[str, Json]:
    rows = _pairs(ours, his, "years")
    out: dict[str, Json] = {k: {"result": MISSING} for k in ("U2", "U2b", "U2c")}
    if not rows:
        return out
    theirs = [float(he["years"]) for _, _, he in rows]
    several = len(rows) >= 2 and len(set(theirs)) >= 2
    good = {"U2": True, "U2b": True, "U2c": True}
    detail: Json = {}
    for key in OUR_TIMES[ours["his_time_covers"]]:
        mine = [float(we[key]) for _, we, _ in rows]
        our_error = sum(abs(m - t) for m, t in zip(mine, theirs, strict=True)) / len(rows)
        fixed_error = sum(abs(FIXED_GUESS_YEARS - t) for t in theirs) / len(rows)
        good["U2"] &= all(abs(m / t - 1.0) <= 0.20 for m, t in zip(mine, theirs, strict=True))
        good["U2b"] &= our_error < fixed_error
        found: Json = {
            "years_ours_his": {r[0]: [m, t] for r, m, t in zip(rows, mine, theirs, strict=True)},
            "our_error_years": round(our_error, 3),
            "fixed_guess_error_years": round(fixed_error, 3),
        }
        if len(rows) >= 4:
            mean = sum(theirs) / len(rows)
            found["his_own_average_error_years"] = round(sum(abs(mean - t) for t in theirs) / len(rows), 3)
            found["rho"] = round(spearman(mine, theirs), 3)
            good["U2c"] &= spearman(mine, theirs) >= 0.8
        elif several:
            good["U2c"] &= mine[theirs.index(min(theirs))] < mine[theirs.index(max(theirs))]
        detail[key] = found
    out["U2"] = _verdict(good["U2"], detail)
    if several:
        out["U2b"], out["U2c"] = _verdict(good["U2b"], detail), _verdict(good["U2c"], detail)
    return out


def _hauler_test(ours: Json, his: Json) -> Json:
    rows = _pairs(ours, his, "haulers")
    if not rows:
        return {"result": MISSING}
    if any(we.get("haulers") is None for _, we, _ in rows):
        return {"result": MISSING, "detail": "his inputs lack the friction, mass, slope or pull per person"}
    detail = {name: [we["haulers"], he["haulers"]] for name, we, he in rows}
    return _verdict(all(abs(m / t - 1.0) <= 0.10 for m, t in detail.values()), detail)


def _volume_test(ours: Json, his: Json) -> Json:
    """Outer shape against outer shape. If his stone leaves out a rock core, ours does too, above that core."""
    core = float(ours.get("rock_core_m3") or 0.0)
    lowest = ROCK_CORE_TOP_M if core else 0.0
    points = [(z, v) for z, v in his.get("cumulative_volume_m3") or [] if z > lowest and v > 0]
    if not points:
        return {"result": MISSING}
    curve = [(0.0, 0.0), *((z, max(0.0, v - core)) for z, v in ours["cumulative_volume_m3"])]
    errors = []
    for z, v in points:
        above = next((i for i, (h, _) in enumerate(curve) if h >= z), len(curve) - 1)
        (z0, v0), (z1, v1) = curve[max(0, above - 1)], curve[above]
        part = min(1.0, (z - z0) / (z1 - z0)) if z1 > z0 else 1.0
        errors.append(abs((v0 + part * (v1 - v0)) / v - 1.0))
    mape = sum(errors) / len(errors)
    return _verdict(mape <= 0.05, {"mean_error": round(mape, 4), "points": len(errors)})


def compare(ours: Json, his: Json) -> dict[str, Json]:
    """Every registered and added test. A test on several plans passes only if every plan passes."""
    return {
        **_speed_tests(ours, his),
        **_time_tests(ours, his),
        "U3": _hauler_test(ours, his),
        "U4": _volume_test(ours, his),
    }


def haulers(mass_kg: float, grade: float, mu_k: float, pull_n: float) -> int:
    """Steady pull over pull per person, the terms of compute_haul_force_bound."""
    slope = math.atan(grade)
    weight_n = mass_kg * load_primitives().gravity_m_s2.central
    return math.ceil(weight_n * (math.sin(slope) + mu_k * math.cos(slope)) / pull_n - 1e-9)


def predict(inputs: Json, folder: Path) -> Json:
    """Run each translated plan once, supply left out."""
    site, prims = load_site(), load_primitives()
    rows = []
    for item in inputs["configurations"]:
        plan = load_plan(folder / item["plan"])
        work = evaluate_engine1_gates(site, prims, plan)
        report = evaluate_plan(
            site, prims, plan, SimulatorConfig(supply_mode="infinite_base", run_micro_des=True)
        )
        rates = []
        for first, last in BANDS:
            band = [w for w in work.course_work if first <= w.course <= last]
            rates.append(sum(w.n_blocks for w in band) / max(sum(w.lift_days for w in band), 1e-9))
        force = item.get("sledge")
        rows.append(
            {
                "name": item["name"],
                "verdict": report.detailed_verdict,
                "band_rates": [round(r, 2) for r in rates],
                "stacking_years": round(work.bulk_stacking_years, 3),
                "with_filling_years": round(work.bulk_stacking_years + work.channel_refill_years, 3),
                "haulers": haulers(**force) if force else None,
            }
        )
    total, curve = 0.0, []
    for course in site.courses:
        total += course.gross_volume_m3
        curve.append([course.z_top_m, round(total, 1)])
    return {
        "his_time_covers": inputs["his_time_covers"],
        "rock_core_m3": inputs.get("rock_core_m3", 0.0),
        "configurations": rows,
        "cumulative_volume_m3": curve,
    }


def main(args: list[str]) -> int:
    if changed := changed_since_freeze():
        print("The engine is not the frozen one:", ", ".join(changed))
        return 1
    if args == ["frozen"]:
        print("The engine is the frozen one.")
        return 0
    if len(args) == 3 and args[0] == "predict":
        source, target = Path(args[1]), Path(args[2])
        if target.exists():
            print(f"{target} exists: the prediction is made once.")
            return 1
        inputs = json.loads(source.read_text())
        if inputs["his_time_covers"] not in OUR_TIMES:
            print("his_time_covers must be one of", ", ".join(OUR_TIMES))
            return 1
        target.write_text(json.dumps(predict(inputs, source.parent), indent=2) + "\n")
        return 0
    if len(args) == 4 and args[0] == "compare":
        ours, his, seals = (Path(a).resolve() for a in args[1:])
        if not _git("ls-files", "--", str(ours)) or _git("status", "--porcelain", "--", str(ours)):
            print("Commit the predictions before comparing.")
            return 1
        if hashlib.sha256(his.read_bytes()).hexdigest() != json.loads(seals.read_text())["results"]:
            print("The results are not the sealed ones.")
            return 1
        print(json.dumps(compare(json.loads(ours.read_text()), json.loads(his.read_text())), indent=2))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
