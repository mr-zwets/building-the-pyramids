"""Hand numbers for the suspected errors (engine helpers only, no plan evaluation)."""
import math,pathlib
from pyramids.core.loaders import *
from pyramids.engine2.ramp_kinematics import haul_trip
from pyramids.engine2.quarry import separate_granite_ramp
D=pathlib.Path(__file__).parent;s=load_site("giza-khufu");r=load_primitives();g=9.793
for f in("t06","e1_granite_ramp_beside_west_road"):
    x=separate_granite_ramp(load_plan(D/f"tests/{f}.yaml"),s,r,"central");print(f,"granite ramp charged: stone %.0f fill %.0f"%(x.extra_stone_m3,x.extra_fill_m3))
p=load_plan(D/"tests/e5_ten_up_one_down.yaml")
for c in(34,60,100,150):
    t=haul_trip(r,p,p.lifting_phases[1],s.courses[c-1],.18,"central");print("course",c,"crew",t.crew,"length %.1f m; one lane down at 1 m/s passes %.0f crews per 26,010 s day"%(t.team_length_m,26010/t.team_length_m))
p=load_plan(D/"tests/e3_smooth_wet_road.yaml")
for c in(34,60,100):
    t=haul_trip(r,p,p.lifting_phases[1],s.courses[c-1],.18,"central");fm=1-3.5*(.22-.12);n2=math.ceil(t.crew/fm)
    th=math.atan(.22);F=s.courses[c-1].typical_block_mass_kg*g*(math.sin(th)+.18*math.cos(th));v2=min(.55,80/(F/n2+70*g*math.sin(th)))
    print("course",c,"G6 crew",t.crew,"at %.2f m/s; G5 footing needs %d at %.2f m/s; person-seconds x%.2f"%(t.speed_m_s,n2,v2,n2*(1/v2+1)/(t.crew*(1/t.speed_m_s+1))))
for lab,dist in(("south foot, engine",450),("west foot",math.hypot(525,565))): print(lab,round(dist),"m; work per kg %.0f J"%(g*(15+.18*dist)))
