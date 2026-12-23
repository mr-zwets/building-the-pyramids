"""Hand calculations around the final plan with the surrogate (own arithmetic, not the judge)."""
import surrogate as g
from surrogate import *
z=lambda n:C[n-1].z_top_m
PH=[(1,85,'A',4,3.4),(86,99,'B',3,2.55),(100,200,'B',5,1.7)]
R={'A':(z(85),.24,17.,.95),'B':(z(200),.285,10.2,0)}
show=lambda n,r:print(f"{n:62s} total {r['total']:6.2f} lift {r['lift']:5.2f} quarry {r['quarry']:5.2f} vol {r['vol']}")
b=model(PH,R,201); show('final plan, surrogate (judge says 24.44)',b)
for bt in (.15,.2,.268): show(f'side batter {bt} = {90-math.degrees(math.atan(bt)):.0f} deg',model(PH,R,201,batter=bt))
R2=dict(R,B=(z(200),.285,13.2,0),A=(z(85),.24,20.,.95)); show('3 m of stairs beside each road',model(PH,R2,201))
# ramp stone uses the same lanes
def lanes_with_ramp_stone():
    r=dict(b); day=26010.;av=.9*.98/1.045
    old=g.ramp_vol; vols=b['vol']; extra=[]
    net=0
    for i,c in enumerate(C):
        e=0
        for k,x in R.items():
            lo,hi=min(x[0],c.z_bottom_m),min(x[0],c.z_top_m); e+=vols[k]*(hi*hi-lo*lo)/x[0]**2
        extra.append(e*RHO/c.typical_block_mass_kg)
    return extra
ex=lanes_with_ramp_stone()
netv=S.gross_volume_m3*.82
core=[c.core_volume_m3*.92 for c in C]
main=[(core[i]*RHO+c.casing_volume_m3*2500)/c.typical_block_mass_kg for i,c in enumerate(C)]
for a,bb in ((86,200),(100,200),(120,200),(150,200)): print('courses',a,bb,'pyramid blocks',round(sum(main[a-1:bb])),'ramp blocks on the same lanes',round(sum(ex[a-1:bb])),'temp ratio %.2f'%(sum(ex[a-1:bb])/sum(main[a-1:bb])))
# rerun with the extra blocks: scale lifting per course
src=open('surrogate.py').read().replace("n=(core[i]*RHO+c.casing_volume_m3*2500)/c.typical_block_mass_kg","n=(core[i]*RHO+c.casing_volume_m3*2500)/c.typical_block_mass_kg+EX[i]").replace("if __name__=='__main__':","if False:")
ns={'EX':ex,'__name__':'x'}; exec(compile(src,'s','exec'),ns); show('ramp stone also uses the lanes',ns['model'](PH,R,201))
ex2=[e for e in ex]; 
# raising: road closed while its new layer is laid
v=sum(b['vol'].values()); print('laying all ramp stone: worker-days',round(v/.8),'years at crew',b['crew'],round(v/.8/b['crew']/300,2))
# narrowing B: 10.2 m wide to course 143, 5.1 m above
o=lambda H,s:.5*H*H*(1/s-1/TB)
sav=5.1*(o(z(200),.285)-o(z(143),.285)); print('stone saved by narrowing B from 10.2 to 5.1 m above course 143:',round(sav),'m3 =',round(sav*1.045/(397.5*300),2),'yr')
print('half of B as chip-filled cells saves quarry years',round(.5*b['vol']['B']*1.045/(397.5*300),2),'chips available m3',round((netv-sum(c.casing_volume_m3 for c in C))*1.045*.12*2300/(.69*1850)))
# stepped-core mantle
h=10; t=h*(1/TB-.268); m=sum(4*c.side_length_m*c.height_m for c in C if 68<c.z_top_m<138)*t/2; print('stepped core h=10: terrace m',round(t,2),'stone left for later m3',round(m), 'terrace ramps m3 per 4 channels',round(4*7*.5*40*10*(4+2.68)))
# return lane
for ph,(cr,f) in {'A at course 35':(159,4),'B at course 100':(81,2)}.items(): L=3+math.ceil(cr/f)*1.1+25; print(ph,'empty teams per day on one lane',round(26010/(L/1.0)))
for a in (120,150,180):
    c=C[a-1]; print(a,'deck',c.side_length_m)
