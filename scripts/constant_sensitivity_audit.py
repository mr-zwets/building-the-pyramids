"""One-at-a-time sensitivity audit of every numeric literal hardcoded in the simulator engines.

For each int/float literal in the audited modules (default: the ``engine1`` gate modules and
``engine2/supply.py``), the literal is scaled by each factor in ``--factors`` (default 0.75 and
1.25), the mutated module is hot-swapped in, and every plan for ``--site`` is re-evaluated
deterministically (``supply_mode=coupled``, no Micro-DES, no shocks, G8 off). The audit records
which literals flip a plan's overall physics verdict (PASS/MARGINAL <-> HARD_FAIL), which gates
change, and the largest change in ``estimated_years_total``.

Skipped literals: exact 0 and +/-1 (identities and guards), ``round()`` digit arguments, and
subscript indices. Integer literals are moved by at least 1 (floor/ceil) so that small counts
still change.

Since v4.0 commit A most contested constants live in evidence/engine-constants.yaml; each field there is
perturbed through PrimitiveSet.engine. The source files on disk are never modified.

A second mode (``--joint N``) draws every group in ``CONTESTED`` simultaneously and independently:
evidence/engine-constants.yaml fields uniformly over their declared ``[low, high]`` band; any remaining
hardcoded literal by a uniform ``[1 - spread, 1 + spread]`` multiplier (default +/-25%) for ``N``
seeded draws and reports, per plan, the fraction of draws in which it still passes. ``CONTESTED``
is keyed by (module, exact stripped source line, value) rather than line number so it survives
unrelated edits; a group whose line no longer exists aborts the run instead of silently skipping.

Reproduce:
    uv run python scripts/constant_sensitivity_audit.py
    uv run python scripts/constant_sensitivity_audit.py --factors 0.9 1.1 --out reports/constant-sensitivity-audit-10pct
    uv run python scripts/constant_sensitivity_audit.py --joint 400
"""

from __future__ import annotations

import argparse
import ast
import glob
import json
import math
import re
import subprocess
import sys
import types
from collections.abc import Callable
from multiprocessing import get_context
from pathlib import Path
from typing import Any

from pyramids.analysis.sensitivity import engine_band_value
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

ROOT = repo_root()
# Dependencies come before the modules that import them, so that _swap_in re-points them correctly.
DEFAULT_MODULES = [
    "pyramids.engine2.ramp_kinematics",
    "pyramids.engine1.gate_common",
    "pyramids.engine1.g1_mass",
    "pyramids.engine1.g2_geometry",
    "pyramids.engine1.g3_geotech",
    "pyramids.engine1.g4_rigging",
    "pyramids.engine1.g5_traction",
    "pyramids.engine1.g6_throughput",
    "pyramids.engine1.gates",
    "pyramids.engine2.supply",
]
CITATION_RE = re.compile(
    r"([A-Z][A-Za-z\-]+( et al\.?| & [A-Z][a-z]+)?,? \(?\d{4}[a-z]?\)?|primitives\.|T[1-4]\b|ASTM|Petrie|Merer)"
)

# Literals that are mathematical or unit identities (radius = d/2, area exponent, wedge 1/3, 4 faces of a
# square perimeter, s/h, MPa->Pa). Perturbing them only shows how close a plan sits to a margin; they are
# not contestable parameters. Matched by (substring of stripped line, value).
IDENTITIES: list[tuple[str, float]] = [
    ("/ 2.0) ** 2", 2.0),
    ("(single_w**2)", 2),
    ("0.5 * (single_w**2)", 0.5),
    ("(1.0 / 3.0)", 3.0),
    ("* (1.0 / 3.0)", 3.0),
    ("(4.0 * check_c.side_length_m", 4.0),
    ("* 1e6", 1e6),
    ("/ 1e6", 1e6),
    ("* 3600.0", 3600.0),
    ("* 365.0", 365.0),
    ("z_mid = 0.5 *", 0.5),
]

# Unsourced engine constants that flip at least one Khufu verdict (or move headcount/duration materially)
# at +/-25% in Simulator v3.2, grouped so that one physical parameter moves as one unit.
# Since v4.0 commit A all but the five ramp headways live in evidence/engine-constants.yaml; a member
# (ENGINE, field, None) perturbs that field everywhere the engine reads it. A member
# (module, exact stripped line, literal value) perturbs a literal still hardcoded in the engine.
# Group names and order are kept from v3.2 so the seeded joint draws stay comparable.
# See docs/contested-constants.md for the argument and the sourcing each one still needs.
ENGINE = "evidence/engine-constants.yaml"
INTEGER_ENGINE_FIELDS = {"megalith_haulers_per_file"}
CONTESTED: list[tuple[str, list[tuple[str, str, float | None]]]] = [
    ("rope_diameter_cap_m", [(ENGINE, "rope_diameter_cap_m", None)]),
    ("rope_derate_splice", [(ENGINE, "rope_splice_efficiency", None)]),
    ("rope_derate_bend", [(ENGINE, "rope_bend_efficiency_redirected", None)]),
    ("rope_derate_wear", [(ENGINE, "rope_wear_efficiency", None)]),
    ("summit_cap_height_frac", [(ENGINE, "summit_cap_height_frac", None)]),
    ("summit_min_step_w_m", [(ENGINE, "summit_min_step_width_m", None)]),
    ("hatnub_max_grade", [(ENGINE, "hatnub_max_grade", None)]),
    ("ier_min_vert_pitch_m", [(ENGINE, "ier_min_vertical_pitch_m", None)]),
    ("meg_file_spacing_m", [(ENGINE, "hauler_file_pitch_m", None)]),
    ("meg_haulers_per_file", [(ENGINE, "megalith_haulers_per_file", None)]),
    ("sheave_min_width_m", [(ENGINE, "sheave_min_pitch_m", None)]),
    ("gallery_sheave_width_frac", [(ENGINE, "gallery_sheave_width_frac", None)]),
    ("shift_heat_factor_1shift", [(ENGINE, "shift_productive_frac_1shift", None)]),
    ("shift_heat_factor_2shift", [(ENGINE, "shift_productive_frac_2shift", None)]),
    ("two_shift_daily_mult", [(ENGINE, "two_shift_daily_multiplier", None)]),
    ("ramp_safety_buffer_m", [(ENGINE, "ramp_safety_buffer_m", None)]),
    ("ramp_turn_90_dwell_s", [(ENGINE, "ramp_turn_90_dwell_s", None)]),
    ("ramp_turn_180_dwell_s", [(ENGINE, "ramp_turn_180_dwell_s", None)]),
    ("internal_tunnel_dwell_s", [(ENGINE, "internal_tunnel_dwell_s", None)]),
    ("pace_ref_mu", [(ENGINE, "pace_reference_mu_k", None)]),
    ("earthwork_m3_worker_loose", [(ENGINE, "earthwork_loose_m3_per_worker_day", None)]),
    ("earthwork_m3_worker_masonry", [(ENGINE, "earthwork_masonry_m3_per_worker_day", None)]),
    ("lever_step_cycle_s", [(ENGINE, "lever_step_cycle_s", None)]),  # added at v4.6
    ("earthwork_crew_frac", [(ENGINE, "earthwork_crew_frac", None)]),
    ("earthwork_m2_per_worker", [(ENGINE, "earthwork_m2_per_worker", None)]),
    ("lever_stack_workforce_frac", [(ENGINE, "stack_workforce_frac", None)]),
    ("temp_finish_serial_frac", [(ENGINE, "temp_finish_serial_frac", None)]),
    ("quarrymen_per_m_face", [(ENGINE, "quarrymen_per_m_face", None)]),
    ("extra_bench_face_gain", [(ENGINE, "extra_bench_face_gain", None)]),
    ("camp_support_ratio", [(ENGINE, "camp_support_ratio", None)]),
    ("quarry_haul_overhead", [(ENGINE, "quarry_haul_overhead", None)]),
    ("rope_bend_straight", [(ENGINE, "rope_bend_efficiency_straight", None)]),  # added at v4.0 commit A
    ("hauler_rank_pitch_m", [(ENGINE, "hauler_rank_pitch_m", None)]),  # literals from v4.0 commit C
    ("hauler_body_mass_kg", [(ENGINE, "hauler_body_mass_kg", None)]),
    ("sledge_length_m", [(ENGINE, "sledge_length_m", None)]),
    ("max_haul_speed_m_s", [(ENGINE, "max_haul_speed_m_s", None)]),
    ("empty_turn_share", [(ENGINE, "empty_turn_share", None)]),  # added at v4.16
    ("turn_box_margin_m", [(ENGINE, "turn_box_margin_m", None)]),  # added at v4.17
    ("solid_ramp_batter", [(ENGINE, "solid_ramp_batter", None)]),  # added at v4.21
    ("empty_return_gap_m", [(ENGINE, "empty_return_gap_m", None)]),  # added at v4.22
    ("levelling_delay_share", [(ENGINE, "levelling_delay_share", None)]),
    ("walk_back_speed_m_s", [(ENGINE, "walk_back_speed_m_s", None)]),
    ("quarry_level_width_m", [(ENGINE, "quarry_level_width_m", None)]),  # added at v4.29
    ("quarry_level_height_m", [(ENGINE, "quarry_level_height_m", None)]),
    ("rolling_stage_m", [(ENGINE, "rolling_stage_m", None)]),
    ("rolling_reset_s", [(ENGINE, "rolling_reset_s", None)]),
    ("rolling_fit_person_s", [(ENGINE, "rolling_fit_person_s", None)]),
    ("rising_beam_setting_days", [(ENGINE, "rising_beam_setting_days", None)]),
]

# Worker globals (populated before fork).
_PLANS: list[tuple[str, Any, Any]] = []
_PRIMS: Any = None
_SOURCES: dict[str, bytes] = {}
_FILES: dict[str, str] = {}
_LITERALS: list[dict[str, Any]] = []
_GROUPS: list[tuple[str, list[int]]] = []


def _collect_literals(mod_name: str, src: bytes) -> list[dict[str, Any]]:
    tree = ast.parse(src)
    skip: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "round":
            for a in node.args[1:]:
                skip.add(id(a))
        if isinstance(node, ast.Subscript):
            for sub in ast.walk(node.slice):
                skip.add(id(sub))
    lines = src.decode().splitlines()
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or isinstance(node.value, bool):
            continue
        if not isinstance(node.value, (int, float)) or id(node) in skip:
            continue
        if node.value in (0, 1) or node.end_lineno != node.lineno:
            continue
        ctx = "\n".join(lines[max(0, node.lineno - 4) : node.lineno])
        out.append(
            {
                "module": mod_name,
                "line": node.lineno,
                "col": node.col_offset,
                "end_col": node.end_col_offset,
                "value": node.value,
                "code": lines[node.lineno - 1].strip(),
                "cited_nearby": bool(CITATION_RE.search(ctx)),
                "identity": any(sub in lines[node.lineno - 1] and node.value == v for sub, v in IDENTITIES),
            }
        )
    out.sort(key=lambda d: (d["line"], d["col"]))
    return out


def _engine_literals(prims: Any) -> list[dict[str, Any]]:
    """One pseudo-literal per field of evidence/engine-constants.yaml (perturbed via PrimitiveSet.engine)."""
    out = []
    for field in type(prims.engine).model_fields:
        c = getattr(prims.engine, field).central
        out.append(
            {
                "module": ENGINE,
                "line": 0,
                "col": 0,
                "end_col": 0,
                "value": int(c) if field in INTEGER_ENGINE_FIELDS else c,
                "code": field,
                "cited_nearby": not getattr(prims.engine, field).source_id.startswith(
                    "unsourced_engine_judgement"
                ),
                "identity": False,
            }
        )
    return out


def _engine_prims(updates: dict[str, float]) -> Any:
    """Copy of the loaded PrimitiveSet with some engine-constant centrals replaced."""
    if not updates:
        return _PRIMS
    eng = _PRIMS.engine
    new_fields = {}
    for field, v in updates.items():
        bv = getattr(eng, field)
        # Values arriving here are already inside [low, high] (joint draws come from engine_band_value);
        # the clip only guards one-at-a-time x factor perturbations against leaving the declared band.
        v = min(bv.high, max(bv.low, v))
        if field in INTEGER_ENGINE_FIELDS:
            v = float(max(1, round(v)))
        new_fields[field] = bv.model_copy(
            update={"central": float(v), "low": min(bv.low, v), "high": max(bv.high, v)}
        )
    return _PRIMS.model_copy(update={"engine": eng.model_copy(update=new_fields)})


def _scaled(value: int | float, factor: float) -> int | float:
    if isinstance(value, int):
        new = math.floor(value * factor) if factor < 1 else math.ceil(value * factor)
        if new == value:
            new = value - 1 if factor < 1 else value + 1
        return new
    return value * factor


def _mutated_source(src: bytes, lit: dict[str, Any], new_value: int | float) -> bytes:
    lines = src.split(b"\n")
    ln = lines[lit["line"] - 1]
    lines[lit["line"] - 1] = ln[: lit["col"]] + repr(new_value).encode() + ln[lit["end_col"] :]
    return b"\n".join(lines)


def _multi_mutated_source(src: bytes, edits: list[tuple[dict[str, Any], int | float]]) -> bytes:
    lines = src.split(b"\n")
    for lit, new_value in sorted(edits, key=lambda e: (e[0]["line"], e[0]["col"]), reverse=True):
        ln = lines[lit["line"] - 1]
        lines[lit["line"] - 1] = ln[: lit["col"]] + repr(new_value).encode() + ln[lit["end_col"] :]
    return b"\n".join(lines)


def _resolve_groups() -> list[tuple[str, list[int]]]:
    groups = []
    for name, members in CONTESTED:
        idxs = []
        for mod, code, value in members:
            hits = [
                i
                for i, lit in enumerate(_LITERALS)
                if lit["module"] == mod and lit["code"] == code and (value is None or lit["value"] == value)
            ]
            if not hits:
                raise SystemExit(f"CONTESTED group {name!r}: no literal {value!r} / field {code!r} in {mod}")
            idxs.extend(hits)
        groups.append((name, idxs))
    return groups


def _run_joint(job: tuple[int, int, float]) -> tuple[int, dict[str, float], dict[str, Any]]:
    import random

    draw, seed, spread = job
    rng = random.Random(seed * 100_003 + draw)
    mults = {name: rng.uniform(1.0 - spread, 1.0 + spread) for name, _ in _GROUPS}
    per_mod: dict[str, list[tuple[dict[str, Any], int | float]]] = {}
    for name, idxs in _GROUPS:
        for i in idxs:
            lit = _LITERALS[i]
            v = lit["value"]
            nv: int | float
            if lit["module"] == ENGINE:
                # Engine-constants fields: uniform over the declared [low, high] band (same random number,
                # re-mapped), identical to pyramids.analysis.sensitivity.compute_engine_constant_pass_rate.
                u = (mults[name] - (1.0 - spread)) / (2.0 * spread)
                nv = engine_band_value(
                    getattr(_PRIMS.engine, lit["code"]), u, integer=lit["code"] in INTEGER_ENGINE_FIELDS
                )
            else:
                nv = max(1, round(v * mults[name])) if isinstance(v, int) else v * mults[name]
            per_mod.setdefault(lit["module"], []).append((lit, nv))
    engine_edits = {lit["code"]: nv for lit, nv in per_mod.pop(ENGINE, [])}
    undo: list[tuple[types.ModuleType, str, Any]] = []
    try:
        for mod, edits in per_mod.items():
            undo += _swap_in(mod, _multi_mutated_source(_SOURCES[mod], edits))
        return draw, mults, _evaluate_all(_engine_prims(engine_edits))
    finally:
        for m, attr, val in reversed(undo):
            setattr(m, attr, val)


def _swap_in(mod_name: str, new_src: bytes) -> list[tuple[types.ModuleType, str, Any]]:
    """Exec mutated source as a fresh module and re-point every imported function at it."""
    orig = sys.modules[mod_name]
    new_mod = types.ModuleType(mod_name)
    new_mod.__file__ = _FILES[mod_name]
    sys.modules[mod_name] = new_mod
    try:
        exec(compile(new_src, _FILES[mod_name], "exec"), new_mod.__dict__)
    finally:
        sys.modules[mod_name] = orig
    replacements: dict[int, Callable[..., Any]] = {}
    for name, obj in vars(orig).items():
        if isinstance(obj, types.FunctionType) and obj.__module__ == mod_name and name in vars(new_mod):
            replacements[id(obj)] = vars(new_mod)[name]
    undo: list[tuple[types.ModuleType, str, Any]] = []
    for m in list(sys.modules.values()):
        if m is None or not getattr(m, "__name__", "").startswith("pyramids"):
            continue
        for attr, val in list(vars(m).items()):
            if id(val) in replacements:
                undo.append((m, attr, val))
                setattr(m, attr, replacements[id(val)])
    return undo


def _evaluate_all(prims: Any = None) -> dict[str, dict[str, Any]]:
    res = {}
    for pid, site, plan in _PLANS:
        try:
            r = evaluate_plan(site, prims or _PRIMS, plan, SimulatorConfig(supply_mode="coupled"))
            res[pid] = {
                "verdict": str(r.overall_physics_verdict),
                "years": float(r.estimated_years_total),
                "fails": sorted(g for g, gr in r.gates.items() if gr.status.value == "HARD_FAIL"),
                "headcount": float(r.engine2_report.peak_total_headcount_required)
                if r.engine2_report
                else 0.0,
            }
        except Exception as exc:  # noqa: BLE001 - a mutation may legitimately break an invariant
            res[pid] = {
                "verdict": "ERROR",
                "years": float("nan"),
                "fails": [type(exc).__name__],
                "headcount": 0.0,
            }
    return res


def _run_mutation(job: tuple[int, dict[str, Any], float]) -> tuple[int, float, dict[str, Any]]:
    idx, lit, factor = job
    new_val = _scaled(lit["value"], factor)
    if lit["module"] == ENGINE:
        return idx, factor, _evaluate_all(_engine_prims({lit["code"]: new_val}))
    src = _mutated_source(_SOURCES[lit["module"]], lit, new_val)
    undo = _swap_in(lit["module"], src)
    try:
        return idx, factor, _evaluate_all()
    finally:
        for m, attr, val in undo:
            setattr(m, attr, val)


def _git_rev() -> str:
    try:
        rev = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain", "--", "src", "evidence"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return f"{rev}{' + uncommitted src/ or evidence/ edits' if dirty else ''}"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _is_fail(v: str) -> bool:
    return "HARD_FAIL" in v or v == "ERROR"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", default="giza-khufu")
    ap.add_argument("--modules", nargs="+", default=DEFAULT_MODULES)
    ap.add_argument("--factors", nargs="+", type=float, default=[0.75, 1.25])
    ap.add_argument("--out", default="reports/constant-sensitivity-audit")
    ap.add_argument("--workers", type=int, default=0)
    ap.add_argument(
        "--joint", type=int, default=0, help="run N joint Monte Carlo draws over CONTESTED instead"
    )
    ap.add_argument(
        "--spread",
        type=float,
        default=0.25,
        help="only affects remaining hardcoded literals; engine-constants.yaml fields always span [low, high]",
    )
    ap.add_argument("--seed", type=int, default=20261221)
    args = ap.parse_args()
    if not 0.0 < args.spread < 1.0:
        raise SystemExit("--spread must be in (0, 1)")

    global _PRIMS
    _PRIMS = load_primitives()
    paths = sorted(
        glob.glob(str(ROOT / "plans/baselines/*.yaml"))
        + glob.glob(str(ROOT / "plans/wildcards/*.yaml"))
        + glob.glob(str(ROOT / "plans/agent-runs/*/plan.yaml"))
    )
    for p in paths:
        plan = load_plan(Path(p))
        if plan.site_id == args.site:
            _PLANS.append((str(Path(p).relative_to(ROOT)), load_site(plan.site_id), plan))

    literals = _LITERALS
    for mod_name in args.modules:
        __import__(mod_name)
        path = sys.modules[mod_name].__file__
        assert path is not None
        _FILES[mod_name] = path
        _SOURCES[mod_name] = Path(path).read_bytes()
        literals.extend(_collect_literals(mod_name, _SOURCES[mod_name]))
    literals.extend(_engine_literals(_PRIMS))

    baseline = _evaluate_all()
    if args.joint:
        _GROUPS.extend(_resolve_groups())
        _joint(args, baseline)
        return
    jobs = [(i, lit, f) for i, lit in enumerate(literals) for f in args.factors]
    print(f"{len(_PLANS)} plans x {len(literals)} literals x {len(args.factors)} factors = {len(jobs)} runs")

    ctx = get_context("fork")
    with ctx.Pool(args.workers or None) as pool:
        results = pool.map(_run_mutation, jobs, chunksize=8)

    rows: list[dict[str, Any]] = [dict(lit, effects={}) for lit in literals]
    for idx, factor, res in results:
        flips, gate_changes, max_dy, max_dhc = [], [], 0.0, 0.0
        for pid, r in res.items():
            b = baseline[pid]
            if _is_fail(b["verdict"]) != _is_fail(r["verdict"]):
                flips.append({"plan": pid, "from": b["verdict"], "to": r["verdict"], "fails": r["fails"]})
            elif r["fails"] != b["fails"]:
                gate_changes.append({"plan": pid, "from": b["fails"], "to": r["fails"]})
            if not math.isnan(r["years"]):
                max_dy = max(max_dy, abs(r["years"] - b["years"]))
            if b["headcount"] > 0 and r["headcount"] > 0:
                max_dhc = max(max_dhc, abs(r["headcount"] / b["headcount"] - 1.0))
        rows[idx]["effects"][str(factor)] = {
            "new_value": _scaled(literals[idx]["value"], factor),
            "verdict_flips": flips,
            "gate_set_changes": gate_changes,
            "max_abs_delta_years": round(max_dy, 3),
            "max_rel_delta_headcount": round(max_dhc, 4),
        }
    for r in rows:
        r["n_flips"] = sum(len(e["verdict_flips"]) for e in r["effects"].values())
        r["max_abs_delta_years"] = max(e["max_abs_delta_years"] for e in r["effects"].values())
        r["max_rel_delta_headcount"] = max(e["max_rel_delta_headcount"] for e in r["effects"].values())

    out = ROOT / args.out
    out.with_suffix(".json").write_text(
        json.dumps(
            {"site": args.site, "factors": args.factors, "baseline": baseline, "literals": rows}, indent=1
        )
    )
    _write_markdown(out.with_suffix(".md"), args, baseline, rows)
    print(f"wrote {out.with_suffix('.json')} and {out.with_suffix('.md')}")


def _joint(args: argparse.Namespace, baseline: dict[str, Any]) -> None:
    jobs = [(d, args.seed, args.spread) for d in range(args.joint)]
    print(
        f"{len(_PLANS)} plans x {args.joint} joint draws over {len(_GROUPS)} contested groups (+/-{args.spread:.0%})"
    )
    with get_context("fork").Pool(args.workers or None) as pool:
        results = pool.map(_run_joint, jobs, chunksize=4)
    plans = list(baseline)
    stats: dict[str, dict[str, Any]] = {}
    for pid in plans:
        ok = [not _is_fail(r[pid]["verdict"]) for _, _, r in results]
        yrs = sorted(r[pid]["years"] for _, _, r in results if not math.isnan(r[pid]["years"]))
        gates: dict[str, int] = {}
        for _, _, r in results:
            for g in r[pid]["fails"]:
                gates[g] = gates.get(g, 0) + 1
        stats[pid] = {
            "baseline": baseline[pid]["verdict"],
            "pass_fraction": sum(ok) / len(ok),
            "years_p10": yrs[len(yrs) // 10] if yrs else float("nan"),
            "years_p50": yrs[len(yrs) // 2] if yrs else float("nan"),
            "years_p90": yrs[(9 * len(yrs)) // 10] if yrs else float("nan"),
            "fail_gate_counts": dict(sorted(gates.items())),
        }
    # Which groups most separate pass from fail for each baseline-PASS plan (difference in mean multiplier).
    drivers: dict[str, list[tuple[str, float]]] = {}
    for pid in plans:
        if _is_fail(baseline[pid]["verdict"]):
            continue
        passed = [m for _, m, r in results if not _is_fail(r[pid]["verdict"])]
        failed = [m for _, m, r in results if _is_fail(r[pid]["verdict"])]
        if not passed or not failed:
            continue
        diffs = []
        for name, _ in _GROUPS:
            mp_ = sum(m[name] for m in passed) / len(passed)
            mf_ = sum(m[name] for m in failed) / len(failed)
            diffs.append((name, round(mf_ - mp_, 4)))
        drivers[pid] = sorted(diffs, key=lambda d: -abs(d[1]))[:5]
    out = ROOT / (args.out + "-joint")
    out.with_suffix(".json").write_text(
        json.dumps(
            {
                "site": args.site,
                "draws": args.joint,
                "spread": args.spread,
                "seed": args.seed,
                "groups": {n: [_LITERALS[i]["code"] for i in idx] for n, idx in _GROUPS},
                "plans": stats,
                "drivers": drivers,
            },
            indent=1,
        )
    )
    L = [
        f"# Joint Contested-Constant Monte Carlo ({args.site})",
        "",
        f"Generated by `uv run python scripts/constant_sensitivity_audit.py --joint {args.joint}"
        f"{'' if args.spread == 0.25 else f' --spread {args.spread:g}'}` (seed `{args.seed}`). Each draw "
        f"draws all {len(_GROUPS)} `CONTESTED` groups independently: `evidence/engine-constants.yaml` fields "
        "uniformly over their declared `[low, high]` band (±25% placeholders, or sourced T3 bands); any "
        f"remaining hardcoded literal by U[{1 - args.spread:g}, {1 + args.spread:g}]. Everything else "
        "(primitives, plans, site data) is held at its loaded value. Coupled supply, no Micro-DES, "
        "no shocks, G8 off.",
        "",
        f"Simulator source: `{_git_rev()}`.",
        "",
        "| Plan | Baseline | Pass fraction | Years P10 / P50 / P90 | HARD_FAIL gate counts |",
        "|---|---|---:|---|---|",
    ]
    for pid, st in sorted(stats.items(), key=lambda kv: (-kv[1]["pass_fraction"], kv[0])):
        name = Path(pid).parent.name if "agent-runs" in pid else Path(pid).stem
        gc = ", ".join(f"{g}:{n}" for g, n in st["fail_gate_counts"].items())
        L.append(
            f"| `{name}` | {st['baseline']} | {st['pass_fraction'] * 100:.0f}% | "
            f"{st['years_p10']:.1f} / {st['years_p50']:.1f} / {st['years_p90']:.1f} | {gc} |"
        )
    L += [
        "",
        "## Top drivers of failure for baseline-PASS plans",
        "",
        "Mean draw position in failing draws minus mean draw position in passing draws, on the "
        "[1 - spread, 1 + spread] scale that each engine field maps linearly onto its [low, high] band "
        "(positive: raising the "
        "constant causes failure).",
        "",
        "| Plan | Drivers |",
        "|---|---|",
    ]
    for pid, ds in drivers.items():
        name = Path(pid).parent.name if "agent-runs" in pid else Path(pid).stem
        L.append(f"| `{name}` | " + ", ".join(f"`{n}` {d:+.3f}" for n, d in ds) + " |")
    out.with_suffix(".md").write_text("\n".join(L) + "\n")
    print(f"wrote {out.with_suffix('.json')} and {out.with_suffix('.md')}")


def _loc(r: dict[str, Any]) -> str:
    if r["module"] == ENGINE:
        return f"engine-constants.yaml:{r['code']}"
    return f"{r['module'].split('.')[-1]}.py:{r['line']}"


def _write_markdown(
    path: Path, args: argparse.Namespace, baseline: dict[str, Any], rows: list[dict[str, Any]]
) -> None:
    fac = " / ".join(f"x{f:g}" for f in args.factors)
    flipping = sorted(
        (r for r in rows if r["n_flips"]), key=lambda r: (-r["n_flips"], -r["max_abs_delta_years"])
    )
    L = [
        f"# Hardcoded-Constant Sensitivity Audit ({args.site})",
        "",
        "Generated by `uv run python scripts/constant_sensitivity_audit.py "
        f"--factors {' '.join(f'{f:g}' for f in args.factors)}`. One literal at a time is scaled {fac} in "
        f"`{'`, `'.join(args.modules)}` and each field of `{ENGINE}`; all {len(baseline)} `{args.site}` plans are re-evaluated "
        "(coupled supply, no Micro-DES, no shocks, G8 off). A *flip* is a change between "
        "PASS/MARGINAL and HARD_FAIL (or an exception).",
        "",
        f"Simulator source: `{_git_rev()}`.",
        "",
        f"- Literals audited: **{len(rows)}**",
        f"- Literals that flip at least one plan verdict: **{len(flipping)}** "
        f"(**{sum(1 for r in flipping if not r['identity'])}** excluding math/unit identities)",
        f"- ...of which have no citation / `primitives.` reference in the 3 preceding lines: "
        f"**{sum(1 for r in flipping if not r['cited_nearby'])}**",
        f"- Literals with no effect on any plan's verdict, duration or headcount at these factors: "
        f"**{sum(1 for r in rows if not r['n_flips'] and not r['max_abs_delta_years'] and not r['max_rel_delta_headcount'])}**",
        "",
        "## Baseline verdicts",
        "",
        "| Plan | Verdict | Years | Failing gates |",
        "|---|---|---:|---|",
    ]
    for pid, b in baseline.items():
        L.append(f"| `{pid}` | {b['verdict']} | {b['years']:.2f} | {','.join(b['fails'])} |")
    L += [
        "",
        "## Literals that flip verdicts (most flips first)",
        "",
        "| # | Location | Value | Kind | Cited? | Flips | Max dYears | Max dHC | Flipped plans (factor: plan -> new verdict) | Code |",
        "|---:|---|---:|---|---|---:|---:|---:|---|---|",
    ]
    for i, r in enumerate(flipping, 1):
        flips = []
        for f, e in r["effects"].items():
            for fl in e["verdict_flips"]:
                name = (
                    Path(fl["plan"]).stem if "agent-runs" not in fl["plan"] else Path(fl["plan"]).parent.name
                )
                flips.append(f"x{float(f):g}: {name} -> {'FAIL' if _is_fail(fl['to']) else 'PASS'}")
        code = r["code"].replace("|", "\\|")
        if len(code) > 110:
            code = code[:107] + "..."
        L.append(
            f"| {i} | `{_loc(r)}` | {r['value']} | "
            f"{'identity' if r['identity'] else 'parameter'} | "
            f"{'yes' if r['cited_nearby'] else '**no**'} | {r['n_flips']} | {r['max_abs_delta_years']:.2f} | "
            f"{r['max_rel_delta_headcount'] * 100:.0f}% | {'<br>'.join(flips)} | `{code}` |"
        )
    L += ["", "## Per-plan fragility", "", "| Plan | Baseline | # literals that flip it |", "|---|---|---:|"]
    counts: dict[str, set[int]] = {pid: set() for pid in baseline}
    for i, r in enumerate(rows):
        for e in r["effects"].values():
            for fl in e["verdict_flips"]:
                counts[fl["plan"]].add(i)
    for pid, s in sorted(counts.items(), key=lambda kv: -len(kv[1])):
        L.append(f"| `{pid}` | {baseline[pid]['verdict']} | {len(s)} |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
