import math,pathlib
from pyramids.core.loaders import *
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine1.gates import evaluate_engine1_gates
P=''
s=load_site('giza-khufu');pr=load_primitives()
print('--- E5 lever lanes_down flag, 10,000 runs')
for t in ('t02','t10','t16'):
    r=evaluate_plan(s,pr,load_plan(pathlib.Path(P+t+'.yaml')),SimulatorConfig(supply_mode='coupled',run_micro_des=True,stochastic_runs=10000)); q=r.stochastic_summary
    print(t,r.estimated_years_total,q.p50_years,q.p90_years,q.on_time_probability)
print('--- E2 level haul: people for the quarry haul at 821*1.17 m3/day'); vol=(2.041e6+.5795e6)/(11.12*300)
def ppl(d): return 1.81*vol*2300*9.81*(15+.18*d)/(80*8.5*3600*.85)
foot=101.2*(1/.2275-11/14); cen=450
print('foot %.0f m from base; m3/d %.0f'%(foot,vol))
half=115; q=(0,-(half+cen)); w=(-(half+foot),0)
dS=abs(cen-foot); dW=math.dist(q,w); print('level distance charged 450; to south foot %.0f, to west foot %.0f'%(dS,dW)); print('people charged %.0f, south %.0f, west %.0f'%(ppl(450),ppl(dS),ppl(dW)))
print('--- E3 foot grip'); g=9.793
for i in (1,40,100):
    m=s.courses[i].typical_block_mass_kg; t=math.atan(.2275); n=math.ceil(m*g*(math.sin(t)+.18*math.cos(t))/120); f=1-3.5*(.2275-.12); print('course',i+1,'G6 crew',n,'G5 crew',math.ceil(n/f),'factor %.3f'%f)
print('--- E4 down lane, course 90: seconds between empties vs time a sledge needs')
from pyramids.engine2.ramp_kinematics import haul_trip,_ramp_headway_parts_s
for t in ('t16','e4_ten_up_one_down'):
    pl=load_plan(pathlib.Path(P+t+'.yaml')); ph=pl.lifting_phases[0]; c=s.courses[89]; h=_ramp_headway_parts_s(pr,pl,ph,c,.18,'central')[0]; tr=haul_trip(pr,pl,ph,c,.18,'central')
    print(t,'one empty every %.0f s; same 25 m gap at 1.0 m/s with full crew needs %.0f s, with a crew of 8 and 10 m gap %.0f s'%(h/ph.lanes_up,(tr.team_length_m+25)/1.0,3+2.2+10))
print('--- E12 setters when the stacking pool is full')
pl=load_plan(pathlib.Path(P+'t16.yaml')); 
for wf in (25000,4000,2500):
    p2=pl.model_copy(update={'disputed_assumptions':pl.disputed_assumptions.model_copy(update={'peak_workforce':wf})}); m=evaluate_engine1_gates(s,pr,p2); w=m.course_work[100]; bd=w.n_blocks/w.lift_days; haul=int(w.haul_people_per_daily_block*bd); st=min(w.max_deck_crews,math.ceil(bd/w.blocks_per_deck_crew_day))*6
    print(wf,'pool',int(.55*wf),'haul',haul,'setters',st,'billed',w.people(bd,1,int(.55*wf)))
print('--- E7 relaying the road'); W=25.8
for i in (40,70,100,130):
    c=s.courses[i]; z=c.z_top_m; H=c.height_m; run=z/.2275; pk=z*(1-.2275*11/14); vol=W*z*(1/.2275-11/14)*H+.1*pk**2*H/.2275
    w=evaluate_engine1_gates(s,pr,pl).course_work[i]; print('course %d: %.0f m3 of ramp stone over a %.0f m road; at 1300 people x 0.8 = %.1f days; the course itself takes %.1f days'%(i+1,vol,run,vol/1040,w.lift_days))
