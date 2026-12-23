"""Own hand model of a plan made only of ground ramps (hatnub, solid stone) plus levers. Not the judge.
phases: (c0,c1,ramp,lanes_up,lane_w). ramps: name->(H,grade,road,reuse_fraction)."""
import csv,math,sys
sys.path.insert(0,'/home/mrzwets/Projects/building-the-pyramids/src')
from pyramids.core import loaders
S=loaders.load_site("giza-khufu"); C=S.courses
TB=math.tan(math.radians(S.slope_deg)); G=9.793; RHO=2300.
def ramp_vol(H,s,w,batter=.10):
    peak=H*(1-s/TB); return .5*w*H*H*(1/s-1/TB)+H/s*batter*peak**2/3
def model(phases,ramps,levers_from=None,wf=35000,verbose=False,reworkq=1.045,batter=.10,fl=1.,fq=1.):
    net=S.gross_volume_m3*.82; vcas=sum(c.casing_volume_m3 for c in C); vcore=net-vcas
    low=sum(c.core_volume_m3 for c in C if c.z_top_m<=14); fb=min(.85,S.gross_volume_m3*.1/low)
    core=[c.core_volume_m3*.92*(1-fb if c.z_top_m<=14 else 1) for c in C]; k=vcore/sum(core)
    day=26010.; av=.9*.98/1.045; lift=[]; hc=[]
    for i,c in enumerate(C):
        n=(core[i]*RHO+c.casing_volume_m3*2500)/c.typical_block_mass_kg
        ph=[p for p in phases if p[0]<=c.course<=p[1]]
        if ph:
            _,_,r,lu,lw=ph[0]; s=ramps[r][1]; th=math.atan(s)
            d=c.typical_block_mass_kg*G*(math.sin(th)+.18*math.cos(th)); cr=max(4,math.ceil(d/120))
            v=min(.55,80/(d/cr+70*G*math.sin(th))); f=max(1,int(lw/.85))
            h=(3+math.ceil(cr/f)*1.1+25)/v; rate=lu*av*day/h
        else:
            st=c.course-levers_from+1; lanes=max(1,min(int(4*c.side_length_m/16),19250//(14*st))); rate=lanes*av*day/2700
        rate=min(rate,max(1,min(int(c.area_m2/45),2800))*day/1500)
        lift.append(n/rate/300); hc.append((c.course,round(rate)))
    vol={r:ramp_vol(*x[:3],batter) for r,x in ramps.items()}
    need=[x*k*1.045 for x in core]
    cred=0
    for r,x in ramps.items():
        if x[3]:
            top=[c.course for c in C if c.z_top_m>=x[0]-1e-6][0]
            rem=sum(c.core_volume_m3 for c in C if c.course>top)*.92
            cr=min(vol[r]*x[3],.3*rem); cred+=cr; left=cr*1.045
            for i in range(top,210):
                u=min(left,need[i]); need[i]-=u; left-=u
    Q=min(int(900*1.55*1.5),int(wf*.3))*.19*300
    for r,x in ramps.items():
        for i,c in enumerate(C):
            lo,hi=min(x[0],c.z_bottom_m),min(x[0],c.z_top_m)
            need[i]+=vol[r]*1.045*(hi*hi-lo*lo)/x[0]**2
    tot=sum(vol.values()); b=tot/.8; bd=b+(tot-cred)/1.6
    area=sum(x[0]/x[1]*x[2] for x in ramps.values())
    crew=max(50,min(wf*.1,bd/300,area/10)); temp=(bd/crew+320*1.045)/300
    head=.65*b/crew/300
    gran0={59:9*4,66:8*4*(45/60)**.7,71:9*4*(45/60)**.7,76:9*4*.7**.7,80:8*4*.7**.7,85:24*4*(32/60)**.7,50:.08}
    pause=[gran0.get(c.course,0)/300 for c in C]
    for a,b2 in zip(phases,phases[1:]): pause[b2[0]-1]+=.25 if a[2]!=b2[2] else (.2 if a[3]!=b2[3] else 0)
    if levers_from: pause[levers_from-1]+=.35
    t=0;st=-head
    for l,q,p in zip(lift,need,pause):
        st+=q/Q*fq; t=max(t+p+l*fl,st)
    out=dict(total=t+.65*temp,lift=sum(lift),quarry=sum(need)/Q,vol={r:round(v) for r,v in vol.items()},cred=round(cred),temp=temp,crew=round(crew),head=head,pause=sum(pause))
    if verbose: print(hc[::12],hc[-12:])
    return {k:(round(v,2) if isinstance(v,float) else v) for k,v in out.items()}
if __name__=='__main__':
    z=lambda n:C[n-1].z_top_m
    print('volumes: along-face ground-standing body, m3 per 0.25 grade, H=138:', round((1/TB-.10)/2*138**3/3/.25), 'batter .27:',round((1/TB-.27)/2*138**3/3/.25))
    for b in (.1,.27):
        for s in (.12,.2,.25,.29): print('perp ramp H=138 w=6 batter',b,'grade',s,round(ramp_vol(138,s,6,b)),'run',round(138/s))
    for s in (.25,.285):
      for w,ph in ((8.5,[(1,30,'B',1,4.25),(31,200,'B',4,1.7)]),(12.75,[(1,30,'B',2,4.25),(31,200,'B',6,1.8)]),(17,[(1,30,'B',3,4.25),(31,200,'B',8,1.88)])):
        print('one ramp',s,w,model(ph,{'B':(z(200),s,w,0)},201))
      for ca in (60,70,85,100,115,130):
        for wa,la,na in ((15.3,2,6),(20.4,3,8)):
          for nb in (1,2,3,4):
            wb=1.7*(nb+1)
            r=model([(1,30,'A',wa==15.3 and 2 or 3,4.6),(31,ca,'A',na,1.8),(ca+1,200,'B',nb,1.7)],{'A':(z(ca),s,wa,.95),'B':(z(200),s,wb,0)},201)
            if r['total']<24.5: print(s,ca,wa,nb,r)
