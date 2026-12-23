from h import *
import math
from r4 import b4
from pyramids.bounds.closed_form import *
H=S.original_height_m;t=math.tan(math.radians(S.slope_deg));g=.115
s=lambda z:S.base_side_m*(1-z/H)
z=0;i=0;F="West North East South".split()
print("channel entry SW corner, corner heights:")
while z<138.06:
    # leg length shrinks as it climbs: L=s(z)-climb/t  (solve)
    L=s(z)/(1+g/t); z2=z+g*L
    if i<8: print(F[i%4],round(z,1),"->",round(z2,1),"leg",round(L),"m; mid",round((z+z2)/2,1))
    z=z2;i+=1
print("legs",i)
def ch(z0,z1,w): return .5*w*w*t*(z1-z0)/g
bz=[S.courses[c-1].z_top_m for c in(80,170,185,200)]
print("bz",bz,"channel vol below ramp head",ch(0,bz[0],8.1),"above",ch(bz[0],bz[1],8.1),ch(bz[1],bz[2],5.4),ch(bz[2],bz[3],4.0))
up=sum(c.core_volume_m3 for c in S.courses[80:]);print("core above c80 gross",up,"net",up*.92,"vol frac above",sum(c.gross_volume_m3 for c in S.courses[80:])/S.gross_volume_m3, "above c200 m3",sum(c.gross_volume_m3 for c in S.courses[200:]))
gw=compute_gravity_wall_equilibrium(bz[0],"dressed_stone_retained",1850,2300,math.radians(35),.6);print(gw)
for m in S.megaliths:
    h=compute_haul_force_bound(m.unit_mass_central_kg,g,.18,P); print(m.id,round(h.steady_pull_n/1e3),"kN",math.ceil(h.steady_pull_n/380),"men; /190:",math.ceil(h.steady_pull_n/190), "slide-back demand/hold",round(g/.18,2),round(g/.14,2))
from pyramids.engine2.ramp_kinematics import _ramp_headway_parts_s,_effective_mu_k
p=ConstructionPlan.model_validate(b4(bench=3))
for c in (2,40,80,81,120,170,171,185,186,200):
    ph=next(q for q in p.lifting_phases if q.course_start<=c<=q.course_end); k=S.courses[c-1]
    dr=k.typical_block_mass_kg*9.793*(math.sin(math.atan(g))+.18*math.cos(math.atan(g)))
    print(c,ph.name,"straight/corner s",[round(x) for x in _ramp_headway_parts_s(P,p,ph,k,.18,"central")],"team",math.ceil(dr/190),"side",round(k.side_length_m,1),"pitch",round(4*k.side_length_m*g,1),"need",round((ph.lanes_up+ph.lanes_down)*ph.lane_width_m*t,1))
