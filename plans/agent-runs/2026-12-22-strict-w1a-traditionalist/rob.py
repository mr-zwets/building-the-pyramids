import random,re,collections,sys
from pathlib import Path
from pyramids.core.loaders import *
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.analysis import sensitivity as s
site=load_site("giza-khufu");P=load_primitives();pl=load_plan(Path(sys.argv[1]))
print("rate400",s.compute_engine_constant_pass_rate(site,P,pl,supply_mode="coupled",n_draws=400))
# same sampler, recording reasons
rng=random.Random(20261221);e=P.engine;C=collections.Counter();n=0
for _ in range(400):
    u={}
    for f in type(e).model_fields:
        b=getattr(e,f);t=(rng.uniform(.75,1.25)-.75)/.5
        u[f]=b.model_copy(update={"central":s.engine_band_value(b,t,integer=f in s.ENGINE_INTEGER_FIELDS)})
    r=evaluate_plan(site,P.model_copy(update={"engine":e.model_copy(update=u)}),pl,SimulatorConfig(supply_mode="coupled"))
    n+=r.overall_physics_verdict=="PASS"
    for k in {(g.gate_id,re.sub(r"[\d.,]+","#",v)[:110]) for g in r.gates.values() for v in g.violations}: C[k]+=1
print(n,C.most_common(12))
for pc in("optimistic","central","pessimistic"):
  for bc in("low","central","high"):
    r=evaluate_plan(site,P,pl,SimulatorConfig(supply_mode="coupled",primitive_corner=pc,bedrock_corner=bc))
    print(pc,bc,r.detailed_verdict,r.estimated_years_total,[v[:160] for g in r.gates.values() for v in g.violations])
r=evaluate_plan(site,P,pl,SimulatorConfig(supply_mode="coupled"))
print(r.overall_worldview_verdict, evaluate_plan(site,P,pl,SimulatorConfig(supply_mode="coupled"),worldview=load_worldviews()["W1a"]).overall_worldview_verdict)
for g in r.gates.values(): print(g.gate_id,g.min_margin,g.details)
print(r.estimated_years_bulk_stacking,r.estimated_years_granite_campaign,r.estimated_years_temp_works_and_finishing,r.total_temp_fill_m3)
print(r.engine2_report)
