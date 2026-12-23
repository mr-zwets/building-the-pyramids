"""Hand checks the simulator cannot do: relay staffing, headway, frame timber, trunnion and pawl strength."""
import math,sys
sys.path.insert(0,'.')
from pyramids.core.loaders import *
from pyramids.engine2.ramp_kinematics import _effective_mu_k
from swing_physics import pump
s=load_site("giza-khufu"); prim=load_primitives(); plan=load_plan(__import__("pathlib").Path(sys.argv[1]))
g=9.793; f_bed=s.bedrock_volume_fraction.central; f_void=s.internal_void_and_porosity_fraction.central
rc=s.core_density_kg_m3.central; rcas=s.casing_density_kg_m3.central
low=sum(c.core_volume_m3 for c in s.courses if c.z_top_m<=s.bedrock_knoll_max_z_m); bl=min(.85,s.gross_volume_m3*f_bed/low)
day=9*3600*.85; tot=0; mandays=0; peak=(0,0); td=0; stagelifts=0; en=0; slow=0
T_HEAD=240.; WAIT=120.
for c in s.courses[:186]:
    core=c.core_volume_m3*(1-f_void)*(1-bl if c.z_top_m<=s.bedrock_knoll_max_z_m else 1)
    M=core*rc+c.casing_volume_m3*rcas; n=M/c.typical_block_mass_kg
    big=c.course<=110; rise=1.318 if big else .879; z=c.z_bottom_m
    st=math.ceil(min(z,84.9)/1.318)+(0 if big else math.ceil((z-84.9)/.879))
    m=c.typical_block_mass_kg
    men=max(6,math.ceil(24*m/5000)) if big else max(6,math.ceil(14*m/2100))
    lines=12 if big else (8 if c.course<=150 else 4)
    v=.18/.786; head_engine=90+2*(z+c.height_m/2)/.786/v
    rate_e=lines*.7644*day/head_engine/1.045     # engine lane rate, pace multiplier not included
    deck=max(1,min(int(c.area_m2/45),2000))*day/1500
    rate=min(rate_e,deck); d=n/rate
    ms=st*(2*men*WAIT+6*T_HEAD)                 # man-seconds per block: crew shared by two swings
    w=rate*ms/day; mandays+=w*d; td+=d; tot+=n; stagelifts+=n*st
    if w>peak[0]: peak=(w,c.course)
    # relay rate if every swing works at 240 s
print("blocks",round(tot),"engine-like days",round(td),"yr",round(td/320,1),"stage lifts M",round(stagelifts/1e6,1))
print("relay crews avg",round(mandays/td),"peak",round(peak[0]),"at course",peak[1])
r=12*.7644*day/240/1.045; print("relay capacity 12 lines at 240 s, blocks/day",round(r))
fr=[(4.2,12*math.ceil(84.9/1.318)),(2.2,8*math.ceil((109.1-84.9)/.879)+4*math.ceil((130.4-109.1)/.879))]
print("frames",fr,"timber m3",round(sum(a*b for a,b in fr)))
# largest block, large swing
p=pump(6340,4.5,45,30,1.2,rj=.12); T=p["Tmax_kN"]*1e3*1.25
print("6.34 t:",p)
d=.24; Lb=.30; print("trunnion bearing FoS (acacia perp 11.5 MPa, 2 journals)",round(11.5e6*d*Lb*2/T,2))
Mb=T/2*.35; Z=math.pi*d**3/32; print("trunnion bending FoS cedar 82x0.45",round(82e6*.45/(Mb/Z),2))
A=8*math.pi*.03**2; der=.7*.95*.84/(1+.032*7); print("hanger rope FoS 8x60 mm on dynamic tension",round(35e6*A*der/T,2),"if 1 lost",round(35e6*A*7/8*der/T,2))
pawl=(6340+600)*g*4.5*math.sin(math.radians(45))/4.0; print("pawl force kN",round(pawl/1e3,1),"FoS on 100 cm2",round(11.5e6*.01/pawl,2))
for m,men in((60000,200),(72000,240)):
    q=pump(m,10,20,men,3.0,rj=.12,frame=4000); T=q["Tmax_kN"]*1e3*1.25; A=48*math.pi*.04**2; der=.7*.95*.84/1.75
    print(m,q,"rope FoS",round(35e6*A*der/T,2),"trunnion 8 journals .24x.35 FoS",round(11.5e6*8*.24*.35/T,2),"slide force kN mu .18",round(m*g*.18/1e3),"men",round(m*g*.18/190))
print("beam stages to 61.5 m",math.ceil(61.5/.603))
for mu in(.07,.2,.3,.4,.5): print("journal mu",mu,{k:v for k,v in pump(4999,4.5,45,24,1.2,rj=.12,mu_j=mu).items() if k in("t","half","eff_block","W_per_man")})
for vz in(1.5,2.0,2.5,3.5): print("pull lost at m/s",vz,{k:v for k,v in pump(4999,4.5,45,24,1.2,rj=.12,v_zero=vz).items() if k in("t","half","eff_block")})
print("small 2.1 t",pump(2100,3.0,45,14,0.9,rj=.10,frame=300))
for mu in (.32,.34,.35,.36,.38): print("journal mu",mu,{k:v for k,v in pump(4999,4.5,45,24,1.2,rj=.12,mu_j=mu).items() if k in("t","half")})
for dm in (24,30,36): print("dry oak 0.48, men/side",dm,{k:v for k,v in pump(4999,4.5,45,dm,1.2,rj=.12,mu_j=.48).items() if k in("t","half")})
n=sum(math.ceil(c.height_m/.603) for c in s.courses if c.course<=85); print("beam stage lifts per beam riding up to course 85",n)
tot_b=0
for m in s.megaliths:
    if m.unit_mass_central_kg>25000: tot_b+=m.count*sum(math.ceil(c.height_m/.603) for c in s.courses if c.z_top_m<=m.elevation_z_m+.5)
print("all beam stage lifts",tot_b,"days at 30 min",round(tot_b*.5/(9*.85)))
