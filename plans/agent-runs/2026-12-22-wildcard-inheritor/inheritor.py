"""Pharaoh 3, the Inheritor: judge one plan on Khufu sites that already hold an older stone body.

The engine, primitives and gates are used unmodified. Only an in-memory copy of the SiteDossier changes.

Older body: a truncated copy of the pyramid's own (stepped) profile, inset horizontally by MANTLE_M on every
side, bedrock knoll inside it. Its flat top z_t is solved so that its net stone equals `share` x Khufu's net
masonry (2,126,292 m3). A central slot is left open above SLOT_Z so that the gallery and chamber stack stay
Khufu's work. What is changed in the copy, and nothing else:
  courses[i].core_volume_m3, courses[i].gross_volume_m3   minus the older body in that course
  gross_volume_m3                                         minus the older body's total
  bedrock_volume_fraction                                 rescaled so bedrock stays the same in m3
Side lengths, areas, heights, casing, all 68 megaliths, quarries and sinks are untouched. Casing is all new.

The older body is then judged as its own small site, with its own labour, time and climate.
Run from the repo root:  uv run --no-sync python <this file> [main|robust|under|old|channels]
"""

import argparse
import json
from pathlib import Path

from pyramids.analysis.sensitivity import compute_engine_constant_pass_rate
from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import (
    ConstructionPlan, DisputedAssumptions, DraftAnimalConfig, LiftingPhase, SimulatorConfig,
)
from pyramids.engine1.simulator import evaluate_plan

HERE = Path(__file__).resolve().parent
MANTLE_M = 12.0
SLOT_Z, SLOT_W, SLOT_L = 17.0, 20.0, 75.0  # Khufu's gallery/chamber trench, assumed, unsourced
F_VOID = 0.08


def log(tag):
    with (HERE / "evals.log").open("a") as fh:
        fh.write(tag + "\n")


def judge(site, prims, plan, tag, **kw):
    log(tag)
    return evaluate_plan(site, prims, plan, SimulatorConfig(
        supply_mode="coupled", run_micro_des=True, stochastic_runs=100, **kw))


def body_by_course(site, z_t):
    """Older stone (gross m3 incl. joints, excl. bedrock) in each course, for a flat top at z_t."""
    v_bed = site.gross_volume_m3 * site.bedrock_volume_fraction.central
    low_core = sum(c.core_volume_m3 for c in site.courses if c.z_top_m <= site.bedrock_knoll_max_z_m)
    out = []
    for c in site.courses:
        h = max(0.0, min(c.z_top_m, z_t) - c.z_bottom_m)
        v = max(0.0, c.side_length_m - 2 * MANTLE_M) ** 2 * h
        if c.z_bottom_m >= SLOT_Z:
            v -= SLOT_W * SLOT_L * h
        if c.z_top_m <= site.bedrock_knoll_max_z_m:
            v -= v_bed * c.core_volume_m3 / low_core  # same spread of bedrock as g6_throughput.py
        out.append(max(0.0, v))
    return out


def solve(site, share):
    target = share * site.net_masonry_volume_m3() / (1 - F_VOID)
    lo, hi = 0.0, 140.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if sum(body_by_course(site, mid)) < target else (lo, mid)
    return hi


def khufu_remaining(site, share):
    if share <= 0:
        return site, 0.0, 0.0
    z_t = solve(site, share)
    x = body_by_course(site, z_t)
    big_x = sum(x)
    g2 = site.gross_volume_m3 - big_x
    k = site.gross_volume_m3 / g2
    b = site.bedrock_volume_fraction
    new = site.model_copy(update={
        "site_id": f"{site.site_id}",
        "gross_volume_m3": g2,
        "bedrock_volume_fraction": b.model_copy(
            update={"low": b.low * k, "central": b.central * k, "high": b.high * k}),
        "courses": [c.model_copy(update={
            "core_volume_m3": c.core_volume_m3 - v, "gross_volume_m3": c.gross_volume_m3 - v})
            for c, v in zip(site.courses, x, strict=True)],
    })
    assert min(c.core_volume_m3 for c in new.courses) >= 0
    want = (1 - share) * site.net_masonry_volume_m3()
    assert abs(new.net_masonry_volume_m3() - want) < 1.0, (new.net_masonry_volume_m3(), want)
    # Engine 1 must place the same net volume as Engine 2 quarries (bedrock cap 0.85 not reached)
    low = sum(c.core_volume_m3 for c in new.courses if c.z_top_m <= 14)
    assert new.gross_volume_m3 * new.bedrock_volume_fraction.central / low < 0.85
    return new, z_t, big_x


def older_site(site, share):
    """The older body as a monument of its own: no casing, no megaliths, wide terraces."""
    z_t = solve(site, share)
    x = body_by_course(site, z_t)
    v_bed = site.gross_volume_m3 * site.bedrock_volume_fraction.central
    low_core = sum(c.core_volume_m3 for c in site.courses if c.z_top_m <= site.bedrock_knoll_max_z_m)
    cs = []
    for c, v in zip(site.courses, x, strict=True):
        if v <= 0:
            continue
        s = c.side_length_m - 2 * MANTLE_M
        bed = v_bed * c.core_volume_m3 / low_core if c.z_top_m <= site.bedrock_knoll_max_z_m else 0.0
        cs.append(c.model_copy(update={"side_length_m": s, "area_m2": s * s, "casing_volume_m3": 0.0,
                                       "core_volume_m3": v + bed, "gross_volume_m3": v + bed}))
    gross = sum(c.gross_volume_m3 for c in cs)
    bed_in = gross - sum(x)
    k = bed_in / gross / site.bedrock_volume_fraction.central
    b = site.bedrock_volume_fraction
    # engine void applies to stone+bedrock gross in G7; rescale so that net = x * (1 - void)
    v = site.internal_void_and_porosity_fraction
    kv = sum(x) / gross
    return site.model_copy(update={
        "name": "Older stepped body", "stepped_terraces": True, "has_grand_gallery": False,
        "gross_volume_m3": gross, "megaliths": [], "courses": cs, "subterranean_works": None,
        "original_height_m": cs[-1].z_top_m, "base_side_m": cs[0].side_length_m,
        "bedrock_volume_fraction": b.model_copy(
            update={"low": b.low * k, "central": b.central * k, "high": b.high * k}),
        "internal_void_and_porosity_fraction": v.model_copy(
            update={"low": v.low * kv, "central": v.central * kv, "high": v.high * kv}),
    }), z_t, sum(x)


def older_plan(site, climate, epoch, crew, days, limit):
    """Short straight ramp to about 30 m; above that a 6 m ramp lying on the body's own terraces."""
    n = len(site.courses)
    split = max((c.course for c in site.courses if c.z_top_m <= 30.0), default=n)
    phases = [LiftingPhase(
        name="ramp", course_start=1, course_end=min(n, split), edge_type="straight_ramp",
        active_faces=["south"], grade_tan_theta=0.10, lanes_up=2, lanes_down=1, lane_width_m=4.0,
        retaining_wall_type="dressed_stone_retained", rope_diameter_m=0.06)]
    if n > split:
        phases.append(LiftingPhase(
            name="terrace-ramp", course_start=split + 1, course_end=n, edge_type="spiral_ramp",
            active_faces=["south", "west", "north", "east"], grade_tan_theta=0.10, lanes_up=1, lanes_down=1,
            lane_width_m=3.4, corner_turn_pad_m=5.0, retaining_wall_type="dressed_stone_retained",
            rope_diameter_m=0.06))
    return ConstructionPlan(
        plan_id="p3-older-body", description="Seasonal crews, one short straight ramp, terraces, 1 bench",
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=epoch, climate_regime=climate, max_duration_years=limit, peak_workforce=crew,
            working_days_per_year=days, effective_shift_hours=7.0, quarry_active_benches=1,
            draft_animals=DraftAnimalConfig(donkeys=200)),
        lifting_phases=phases)


def show(tag, r):
    e, s = r.engine2_report, r.stochastic_summary
    m = {g: f"{v.min_margin:+.2f}{'' if v.status.value == 'PASS' else '(' + v.status.value + ')'}"
         for g, v in r.gates.items()}
    print(f"{tag}: {r.detailed_verdict} base={r.estimated_years_total} P50={s.p50_years} P90={s.p90_years} "
          f"on_time={s.on_time_probability} heads={e.peak_total_headcount_required} "
          f"fill={r.total_temp_fill_m3:.0f} wall={e.ramp_masonry_volume_m3:.0f} | "
          f"bulk={r.gates['G6'].details['bulk_stacking_years']} quarry={e.quarry_constrained_years} "
          f"tura={e.tura_barge_years} granite={r.estimated_years_granite_campaign}+{e.granite_stall_years} "
          f"temp={r.estimated_years_temp_works_and_finishing} trans={r.gates['G6'].details['transition_years']} "
          f"| Cu={e.copper_abrasion_loss_tonnes}/{e.copper_budget_limit_tonnes} fuel={e.total_biomass_fuel_kt} "
          f"G7={e.governing_upstream_bottleneck} stack={e.stacking_workers} dead={r.micro_des_audit.deadlocks_detected}")
    print("    ", m)
    for g in r.gates.values():
        for v in g.violations:
            print("     ->", g.gate_id, f"z={g.worst_elevation_m}", v)


def geometry(site, shares):
    for sh in shares:
        _, z_t, x = khufu_remaining(site, sh)
        print(f"share {sh:.0%}: flat top z={z_t:.1f} m, older stone {x*(1-F_VOID):,.0f} m3 net, "
              f"older footprint {site.courses[0].side_length_m-2*MANTLE_M:.0f} m")


def channels(site, plan):
    """Stone left out for the open channels and put back afterwards; the engine does not charge the delay."""
    tan_f, tot = 14 / 11, 0.0
    for p in plan.lifting_phases:
        if p.edge_type.value != "integrated_edge_ramp":
            continue
        w = (p.lanes_up + p.lanes_down) * p.lane_width_m
        dz = site.courses[p.course_end - 1].z_top_m - site.courses[p.course_start - 1].z_bottom_m
        n = len(p.active_faces)
        v = 0.5 * w * w * tan_f * dz / p.grade_tan_theta * n
        side = site.courses[p.course_end - 1].side_length_m
        print(f"{p.name}: width {w:.1f} m, {n} channel(s), {v:,.0f} m3 left open, pitch at top "
              f"{4*side*p.grade_tan_theta/n:.2f} m vs {w*tan_f:.2f} m back wall")
        tot += v
    print(f"total put back last: {tot:,.0f} m3 = {tot*0.92*2300/1700:,.0f} blocks of 1.7 t")
    return tot


def underground(site):
    """Own estimate for 10,500 m3: headings x cutters x rate, one shift, with ventilation held at 0.8."""
    for vol, label in ((636.0, "engine's mapped 636 m3"), (10500.0, "10,500 m3")):
        for heads in (1, 4, 8, 16):
            for area, cut in ((1.26, 1.55), (4.0, 4.0)):
                rate = heads * cut * 0.42 * 2.2 * 0.8
                print(f"  {label}: {heads:2d} headings, {area} m2 face: {rate:5.1f} m3/day, "
                      f"{vol/rate/300:6.1f} yr, spoil {vol/rate and rate*2.3:5.1f} t/day")


def under(site, prims, plan):
    base = plan.subterranean_plan
    shafts = lambda n: base.model_copy(update={"ventilation_strategy": "return_vent_shafts", "extra_vent_shafts": n})
    for sh, scale, depth, sp, tag in (
        (0.0, 1.0, None, base, "mapped, one heading"), (0.0, 16.5, None, base, "10,500 m3, one heading"),
        (0.0, 16.5, None, shafts(4), "10,500 m3, 4 extra shafts"),
        (0.0, 16.5, None, shafts(8), "10,500 m3, 8 extra shafts"),
        (0.0, 16.5, 45.0, shafts(8), "10,500 m3, 8 extra shafts, 45 m deep"),
        (0.3, 16.5, None, base, "30% inherited, 10,500 m3, one heading"),
        (0.3, 16.5, None, shafts(8), "30% inherited, 10,500 m3, 8 extra shafts")):
        r = judge(khufu_remaining(site, sh)[0], prims, plan.model_copy(update={"subterranean_plan": sp}),
                  "under " + tag, include_subterranean_works=True, subterranean_volume_scale=scale,
                  subterranean_depth_override_m=depth)
        show(tag, r)
        a = r.subterranean_audit
        print(f"     tunnel={a.tunnel_volume_m3} cavern={a.cavern_volume_m3} shafts={a.vent_shaft_volume_m3} "
              f"tunnel_yr={a.tunnel_excavation_years} cavern_yr={a.cavern_excavation_years} "
              f"sub_yr={a.total_subterranean_years} delay={a.critical_path_delay_years} O2h={a.o2_lamp_endurance_hours} "
              f"vent={a.ventilation_efficiency} blind={a.effective_blind_heading_m} crew={a.peak_underground_workers} "
              f"seep={a.karst_seepage_m3_per_day} crown={a.crown_pillar_fos} roof={a.roof_delamination_fos}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="?", default="main")
    ap.add_argument("--shares", type=float, nargs="*", default=[0.0, 0.10, 0.30, 0.60])
    a = ap.parse_args()
    site, prims, plan = load_site(), load_primitives(), load_plan(HERE / "plan.yaml")
    geometry(site, [s for s in a.shares if s > 0])
    if a.what == "main":
        for sh in a.shares:
            show(f"KHUFU PHASE, inherited {sh:.0%}", judge(khufu_remaining(site, sh)[0], prims, plan, f"main {sh}"))
    elif a.what == "robust":
        out = {}
        for sh in a.shares:
            log(f"robustness(400 draws) {sh}")
            out[str(sh)] = compute_engine_constant_pass_rate(
                khufu_remaining(site, sh)[0], prims, plan, supply_mode="coupled", n_draws=400)
            print(sh, out[str(sh)])
        (HERE / "robustness.json").write_text(json.dumps(out))
    elif a.what == "old":
        for sh, cl, ep, crew, days, lim in (
            (0.10, "late_ahp_arid", 2800, 5000, 120, 150), (0.30, "late_ahp_arid", 2800, 5000, 120, 150),
            (0.60, "late_ahp_arid", 2800, 6000, 120, 150), (0.60, "green_sahara_wet", 5000, 6000, 90, 400)):
            os_, z, _ = older_site(site, sh)
            r = judge(os_, prims, older_plan(os_, cl, ep, crew, days, lim), f"old {sh} {cl}")
            show(f"OLDER BODY {sh:.0%} {cl} {ep} BC", r)
    elif a.what == "under":
        under(site, prims, plan)
    elif a.what == "channels":
        channels(site, plan)
        underground(site)


if __name__ == "__main__":
    main()
