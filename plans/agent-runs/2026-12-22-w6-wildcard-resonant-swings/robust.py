import sys,random,collections
from pyramids.core.loaders import *
from pyramids.analysis.sensitivity import *
from pyramids.analysis import sensitivity as S
from pyramids.engine1.simulator import evaluate_plan
from pyramids.core.schemas import SimulatorConfig
s=load_site("giza-khufu");p=load_primitives();pl=load_plan(__import__("pathlib").Path(sys.argv[1]))
print("pass rate",compute_engine_constant_pass_rate(s,p,pl,supply_mode="coupled",n_draws=400))
if len(sys.argv)>2:
  rng=random.Random(20261221);e=p.engine;C=collections.Counter()
  for _ in range(400):
    u={}
    for f in type(e).model_fields:
        b=getattr(e,f);x=(rng.uniform(.75,1.25)-.75)/.5
        u[f]=b.model_copy(update={"central":S.engine_band_value(b,x,integer=f in S.ENGINE_INTEGER_FIELDS)})
    r=evaluate_plan(s,p.model_copy(update={"engine":e.model_copy(update=u)}),pl,SimulatorConfig(supply_mode="coupled"))
    for k,q in r.gates.items():
        for v in q.violations: C[k+" "+v[:95]]+=1
  for k,v in C.most_common(12):print(v,k)
