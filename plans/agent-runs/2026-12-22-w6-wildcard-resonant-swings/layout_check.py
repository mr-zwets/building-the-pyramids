"""Clearance of neighbouring swings on the 51.84 deg face (x along face, y inward, z up). Boxes and leg segments, sampled."""
import math,itertools
def run(L,rise,plen,pw,load_h,b,far,delta,label):
    # b = near-leg splay (towards the neighbour), far = far-leg splay
    th=math.radians(45); run_in=rise/1.2723; s=L*math.sin(th)+plen+delta
    # station k: bottom centre x alternates 0,s ; plane y=k*run_in ; z=k*rise ; may swing both ways (free backswing)
    st=[((0 if k%2==0 else s),k*run_in,k*rise) for k in range(6)]
    def box(k,p): 
        x,y,z=st[k]; X=x+L*math.sin(p); Z=z+L*(1-math.cos(p))
        return (X-plen/2,X+plen/2,y-pw/2,y+pw/2,Z-0.2,Z+load_h)
    def gap(a,b):
        d=[max(a[2*i]-b[2*i+1],b[2*i]-a[2*i+1]) for i in range(3)]; return max(d)
    angs=[th*i/12 for i in range(-12,13)]
    g1=9;w=None
    for d in (1,2,3):
        for p,q in itertools.product(angs,angs):
            if d%2==1 and p!=0 and q!=0: continue   # interlock: adjacent swings never move together
            v=gap(box(0,p),box(d,q))
            if v<g1: g1=v;w=(d,round(math.degrees(p)),round(math.degrees(q)))
    # legs of station k: 4 legs, planes y+-(pw/2+0.15+0.1), foot +-b, 0.2 thick, sampled as small boxes
    def legs(k):
        x,y,z=st[k]
        for sy in(-1,1):
            for sx in(-1,1):
                for i in range(41):
                    f=i/40; near=(1 if k%2==0 else -1); cx=x+sx*(b if sx==near else far)*f; cz=z+L*(1-f)
                    yy=y+sy*(pw/2+0.25); yield (cx-.1,cx+.1,yy-.1,yy+.1,cz-.1,cz+.1)
    g2=9;w2=None
    for a,c in itertools.product(range(2,4),range(0,6)):
        if a==c: continue
        for p in angs:
            for lg in legs(c):
                v=gap(box(a,p),lg)
                if v<g2: g2=v;w2=(c-a,round(math.degrees(p)))
    width=2*L*math.sin(th)+s+plen
    print(label,"offset",round(s,2),"line width",round(width,1),"m; load-load gap",round(g1,2),w,"; load-leg gap",round(g2,2),w2)
run(4.5,1.318,2.4,1.5,1.3,1.1,4.5,0.2,"large swing")
run(3.0,.879,1.5,0.9,0.9,0.65,3.0,0.15,"small swing")
run(4.5,1.318,2.4,1.5,1.3,1.1,4.5,-2.4,"large, no sideways offset")
# overturning about the near foot, block 6.34 t + 0.6 t platform, held at 45 deg; ballast on far foot, FoS 1.5
m=6.94; print("far-foot ballast t", round(1.5*m*(4.5*math.sin(math.radians(45))-1.1)/(4.5+1.1),2))
