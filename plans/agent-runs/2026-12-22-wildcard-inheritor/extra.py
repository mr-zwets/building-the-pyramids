"""Extra checks: pessimistic primitives, and which gates fail in the constant draws (first 100 draws)."""
import random
from collections import Counter
from inheritor import HERE, khufu_remaining, log
from pyramids.analysis.sensitivity import ENGINE_INTEGER_FIELDS, engine_band_value
from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

site, prims, plan = load_site(), load_primitives(), load_plan(HERE / "plan.yaml")
for sh in (0.0, 0.6):
    log(f"pessimistic {sh}")
    r = evaluate_plan(khufu_remaining(site, sh)[0], prims, plan,
                      SimulatorConfig(supply_mode="coupled", primitive_corner="pessimistic", bedrock_corner="low"))
    print("PESSIMISTIC", sh, r.detailed_verdict, r.estimated_years_total)
    for g in r.gates.values():
        for v in g.violations:
            print("  ", g.gate_id, g.worst_elevation_m, v)
rng, eng, tally = random.Random(20261221), prims.engine, Counter()
for _ in range(100):
    up = {}
    for f in type(eng).model_fields:
        u = (rng.uniform(0.75, 1.25) - 0.75) / 0.5
        bv = getattr(eng, f)
        up[f] = bv.model_copy(update={"central": engine_band_value(bv, u, integer=f in ENGINE_INTEGER_FIELDS)})
    r = evaluate_plan(site, prims.model_copy(update={"engine": eng.model_copy(update=up)}), plan,
                      SimulatorConfig(supply_mode="coupled"))
    for g in r.gates.values():
        for v in g.violations:
            tally[(g.gate_id, v[:75])] += 1
print(*tally.most_common(), sep="\n")
