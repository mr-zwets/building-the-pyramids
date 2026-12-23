"""Hand calculation of what the schema cannot express. No plan evaluation."""
import math,pickle,pathlib
from pyramids.core.loaders import load_site,load_primitives,load_plan
from pyramids.engine2.ramp_kinematics import _ramp_headway_parts_s,haul_trip
D=pathlib.Path(__file__).parent; k=pickle.load(open(D/"sched.pkl","rb"))
s=load_site("giza-khufu");pr=load_primitives();pl=load_plan(D/"plan.yaml");C=s.courses;H=146.59;B=230.363;T=14/11;g=9.793;mu=.18
e=k["ends"]; day=300
print("deck: course, z, year laid"); [print("  ",c,round(C[c-1].z_top_m,1),round(e[c-1],2)) for c in(20,33,45,50,59,66,76,85,100,160,175,210)]
# 1. granite: cutting hours per tier in the order needed, 450 cutters, 2 years of head start (the engine's own numbers)
G=[m for m in s.megaliths if "granite" in m.lithology]
def hrs(m):
    a=m.count*2*(m.length_m*m.width_m+m.length_m*m.height_m+m.width_m*m.height_m)*m.dressed_face_fraction
    v=a*m.dressing_depth_cm*1e4*1.045; return v*m.saw_fraction/9*2+v*(1-m.saw_fraction)/12
cum=0; board={}
for m in sorted(G,key=lambda m:m.elevation_z_m):
    cum+=hrs(m); t=cum/(300*8.5*450)-2.0
    z=next((C[i].z_top_m for i,x in enumerate(e) if x>=t),None); board[m.id]=(t,max(z,0) if t>0 else 0)
    print(f"  {m.id}: last beam cut in year {t:.2f} after laying starts; deck then at {board[m.id][1]:.1f} m; needed at {m.elevation_z_m} m")
# 2. riding: one course at a time up a wedge of slope 0.10
moves=0;man=0;by={}
for m in s.megaliths:
    z0=board.get(m.id,(0,20.0))[1]
    if m.lithology!="aswan_granite": z0=20.0
    n=[c for c in C if c.z_bottom_m>=z0-.01 and c.z_top_m<=m.elevation_z_m+.5]
    moves+=m.count*len(n)
    for c in n: by[c.course]=by.get(c.course,0)+m.count
    for mass,lab in((m.unit_mass_central_kg,"c"),(m.unit_mass_high_kg,"hi")):
        th=math.atan(.10); F=mass*g*(math.sin(th)+1.25*mu*math.cos(th)); 
        if lab=="c": crew=math.ceil(F/380); f0=F
        else: crewh=math.ceil(F/380)
    print(f"  {m.id}: boards at {z0:.0f} m, rides {len(n)} courses, start-up pull {f0/1e3:.0f} kN, crew {crew} (heaviest {crewh}); on the 0.12 road {mass*0+m.unit_mass_central_kg*g*(.1191+.225*.9929)/380:.0f}")
print("  moves",moves,"busiest course",max(by.items(),key=lambda x:x[1]))
worst=0
for c,n in by.items():
    d=(e[c-1]-e[c-2])*day; 
    worst=max(worst,(n/d,c,d))if worst else (n/d,c,d)
print("  busiest: %.1f moves per day at course %d (%.0f days)"%worst,"; whole ride",round(e[84]-e[19],2),"yr, mean",round(moves/((e[84]-e[19])*300),2),"per day")
# 3. closing the roads
def rate(w,up,down,c=C[159]):
    p=pl.lifting_phases[1].model_copy(update=dict(lanes_up=up,lanes_down=down,corner_turn_pad_m=max(w,4.2)))
    gap=max(_ramp_headway_parts_s(pr,pl,p,c,mu,"central")); r=up*.9*.98*26010/gap/1.045*(1 if down else .42); return r*c.typical_block_mass_kg/2300
tri=lambda w:.5*w*w*T
def closing(path,w0=14.0):
    out=[]
    for w,w2,up,down,f in((14,10.5,2,1,1),(10.5,7,1,1,1),(7,3.5,1,0,1),(3.5,0,1,0,.5)):
        if w<=w0: v=(tri(w)-tri(w2))*path; out.append((w,w2,v,v/rate(max(w2,3.5),up,down)/300/f))
    return out
L2=C[99].z_top_m/.12; L1=C[159].z_top_m/.12; Ln=(C[174].z_top_m-C[159].z_top_m)/.12
for n,L in(("road 2",L2),("road 1",L1)):
    o=closing(L); print(n,round(L),"m, notch %.0f m3"%sum(x[2] for x in o),[(a,b,round(v),round(t,2)) for a,b,v,t in o],"total yr %.2f"%sum(x[3] for x in o))
n1=closing(Ln,10.5); print("narrow top part",round(sum(x[2] for x in n1)),"m3",round(sum(x[3] for x in n1),2),"yr")
total=sum(x[2] for x in closing(L1)+closing(L2)+n1); print("left out in all %.0f m3 = %.1f%% of the pyramid"%(total,100*total/s.gross_volume_m3))
print("time from end of course 100 to 210 %.2f; from 160 %.2f; from 175 %.2f"%(e[-1]-e[99],e[-1]-e[159],e[-1]-e[174]))
print("engine: transitions+refill",k["m"],"pause",sum(k["pause"]))
