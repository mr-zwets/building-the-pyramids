from h import *
import yaml
from diag import diag
from pyramids.analysis.sensitivity import compute_engine_constant_pass_rate, compute_primitive_survival, compute_minimum_workforce_cap
from pyramids.core.loaders import load_plan
import pathlib
p=load_plan(pathlib.Path(D+"/plan.yaml"))
print("engine_constant_pass_rate(400) =",compute_engine_constant_pass_rate(S,P,p,supply_mode="coupled",n_draws=400))
print("primitive survival (9 corners) =",compute_primitive_survival(S,P,p))
for pc in("pessimistic",):
  for bc in("low","central","high"):
    r=evaluate_plan(S,P,p,SimulatorConfig(supply_mode="coupled",primitive_corner=pc,bedrock_corner=bc)); print(pc,bc,r.detailed_verdict,r.estimated_years_total,[v for g in r.gates.values() for v in g.violations])
r=ev("FINAL",yaml.safe_load(open(D+"/plan.yaml")))
print(r.model_dump_json(indent=1))
