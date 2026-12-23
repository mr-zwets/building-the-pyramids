"""Failure reasons in the joint engine-constant draws (same sampler and seed as compute_engine_constant_pass_rate)."""
import random, re, collections
from h import *
from pyramids.analysis.sensitivity import engine_band_value, ENGINE_INTEGER_FIELDS
def diag(d,n=400,seed=20261221):
    plan=ConstructionPlan.model_validate(d); rng=random.Random(seed); eng=P.engine; c=collections.Counter(); ok=0; yrs=[]
    for _ in range(n):
        up={}
        for f in type(eng).model_fields:
            bv=getattr(eng,f); u=(rng.uniform(.75,1.25)-.75)/.5
            up[f]=bv.model_copy(update={"central":engine_band_value(bv,u,f in ENGINE_INTEGER_FIELDS)})
        r=evaluate_plan(S,P.model_copy(update={"engine":eng.model_copy(update=up)}),plan,SimulatorConfig(supply_mode="coupled"))
        yrs.append(r.estimated_years_total)
        if r.overall_physics_verdict=="PASS": ok+=1
        for k in {g+": "+re.sub(r"[\d.,]+","#",v)[:120] for g,x in r.gates.items() for v in x.violations}: c[k]+=1
    print(ok/n, "yrs p5/50/95/max",[sorted(yrs)[int(q*(n-1))] for q in (.05,.5,.95,1)]); [print("  ",v,k) for k,v in c.most_common(12)]
    return ok/n
if __name__=="__main__":
    from r3 import b3
    diag(b3(up=5,g=.115))
