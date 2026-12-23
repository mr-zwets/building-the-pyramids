"""Hand physics of the resonant swing stair (time-stepped pendulum, SI units)."""
import math
g=9.793
def pump(m,L,th0_deg,men,r,mu_j=0.20,rj=0.10,f_man=190.,v_zero=2.5,frame=600.,dt=5e-4):
    """Two teams of `men` pull in turn on arms at radius r. Linear force loss with rope speed (0 at v_zero).
    m = block; frame = platform+sling mass. Coulomb journal friction mu_j at radius rj."""
    M=m+frame; I=M*L*L; th=0.02; w=0.; t=0.; Wcrew=0.; n=0; thmax=math.radians(th0_deg); peak=0.; Tmax=0.;Hmax=0.
    vmax=0.
    while t<600:
        d=1 if w>0 or (w==0 and th<0) else -1
        v=abs(w)*r
        F=men*f_man*max(0.,1-v/v_zero)
        T=M*g*math.cos(th)+M*L*w*w
        a=(-M*g*L*math.sin(th)+d*F*r-d*mu_j*T*rj)/I
        w2=w+a*dt; th+=w2*dt; t+=dt; Wcrew+=F*abs(w2)*r*dt
        Tmax=max(Tmax,T); Hmax=max(Hmax,abs(T*math.sin(th))); vmax=max(vmax,v)
        if w*w2<0:
            n+=1; peak=abs(th)
            if peak>=thmax: break
        w=w2
        if abs(th)>=thmax: n+=1; break
    lift=M*g*L*(1-math.cos(thmax))
    return dict(t=round(t,1),half=n,crew_kJ=round(Wcrew/1e3,1),pay_kJ=round(m*g*L*(1-math.cos(thmax))/1e3,1),
      eff_block=round(m*g*L*(1-math.cos(thmax))/Wcrew,2),Tmax_kN=round(Tmax/1e3,1),T_over_W=round(Tmax/M/g,2),Hmax_kN=round(Hmax/1e3,1),
      rope_v=round(vmax,2),gain=round(M*g/(men*f_man),1),W_per_man=round(Wcrew/t/(2*men),0),rise=round(L*(1-math.cos(thmax)),2))
if __name__=="__main__":
    print("bulk"); 
    for m,men in ((5000,24),(4781,24),(2500,14),(1500,10)):
        print(m,men,pump(m,4.5,45,men,1.2,rj=.12))
    print(6340,30,pump(6340,4.5,45,30,1.2,rj=.12)); print("small",pump(1800,3.0,45,12,0.9,frame=300))
    print("beam")
    for m,men in ((60000,200),(72000,240)):
        print(m,men,pump(m,10,20,men,3.0,rj=0.12,frame=4000))
    print("friction doubled",pump(5000,4.5,45,24,1.2,rj=.12,mu_j=0.4))
    # frame sliding ballast at the held position and through the swing
    th=math.radians(45); W=5600*g; worst=0
    for i in range(0,451):
        p=math.radians(i/10); T=W*(3*math.cos(p)-2*math.cos(th)); worst=max(worst,1.5*T*math.sin(p)/0.6-T*math.cos(p))
    print("ballast incl. frame weight for sliding FoS 1.5, mu 0.6 [t]",round(worst/g/1e3,2))
