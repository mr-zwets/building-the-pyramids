"""One-page closed-form limits by height. Reads only the site's course table; no plan is evaluated."""
import csv, math
C=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(open('/home/mrzwets/Projects/building-the-pyramids/evidence/sites/giza-khufu/courses.csv'))]
G=9.793; MU=.18; F=120.; P=80.; DAY=8.5*3600*.85; D=300; AV=.9*.98/1.045; TB=14/11
KN=2593039*.10/sum(c['core_volume_m3'] for c in C if c['z_top_m']<=14)
def blocks(c):
    core=c['core_volume_m3']*.92*((1-KN) if c['z_top_m']<=14 else 1)
    return (core*2300+c['casing_volume_m3']*2500)/c['typical_block_mass_kg'], core
def ramp(c,s,lane,ropes=4):
    m=c['typical_block_mass_kg'];t=math.atan(s);drag=m*G*(math.sin(t)+MU*math.cos(t))
    n=max(4,math.ceil(drag/F)); v=min(.55,P/max(drag/n+70*G*math.sin(t),60))
    train=3+math.ceil(n/int(lane/.85))*1.1; z=(c['z_bottom_m']+c['z_top_m'])/2; L=z/math.sin(t)
    return n,v,train,(train+25)/v,n*(L/v+L)/DAY
if __name__=='__main__':
    tot=sum(blocks(c)[1] for c in C); print('core m3 %.0f blocks %.0f'%(tot,sum(blocks(c)[0] for c in C)))
    print('z  side area blocks/m  | grade .10/.15/.2275/.25: crew, blocks/lane-day, person-days/block | corner s | deck/day | lever/lane-day 8.1')
    for i in (1,18,40,60,80,100,120,140,160,180,195,205):
        c=C[i]; b,_=blocks(c); r=[]
        for s in (.10,.15,.2275,.25):
            n,v,tr,h,pd=ramp(c,s,3.4); r.append('%3d %3.0f %.1f'%(n,DAY/h*AV,pd))
        n,v,tr,h,_=ramp(c,.10,3.4)
        print('%5.1f %5.1f %6.0f %6.0f %.1ft | %s | %.0f | %.0f'%(c['z_top_m'],c['side_length_m'],c['area_m2'],b/c['height_m'],c['typical_block_mass_kg']/1e3,' | '.join(r),120+tr/v,max(1,int(c['area_m2']/45))*DAY/1500))
    print('\nquarry years by benches (core only / +300k / +500k ramp stone):')
    for n in range(1,6):
        r=int(900*(1+.55*(n-1))*1.5)*.19; print(n,round(r),*(round((tot+x)*1.045/r/D,1) for x in (0,3e5,5e5)))
    print('\nstraight ramp, then levers: H, grade, lanes(up+down)xwidth -> stone k m3, ramp build yr(x0.65), lift years ramp, lever yr, blocks left')
    for s in (.12,.18,.2275,.25):
      for H in (66,85,100,110,120,130):
        top=min(range(210),key=lambda i:abs(C[i]['z_top_m']-H)); H1=C[top]['z_top_m']
        for up,dn,w in ((4,1,3.4),(5,1,3.4),(6,1,3.4),(6,2,3.4)):
            W=(up+dn)*w; pk=H1*(1-s/TB); run=H1/s
            V=.5*W*H1**2*(1/s-1/TB)+run*.1*pk**2/3
            yr=V*(1/.8+1/1.6)/min(2500,W*run/10)/D*.65
            lift=sum(blocks(c)[0]/(up*DAY/ramp(c,s,w)[3]*AV) for c in C[:top+1])/D
            lev=0
            for i in range(top+1,210):
                c=C[i]; pp=(i-top)*14; ln=min(max(1,int(4*c['side_length_m']/16)),max(1,13750//pp)); lev+=blocks(c)[0]/(ln*DAY/2700*AV)/D
            if run<=750: print('%5.1f %.4f %d+%d W=%4.1f | %4.0f | %.2f | %5.1f | %.1f | %6.0f | side %.0f'%(H1,s,up,dn,W,V/1e3,yr,lift,lev,sum(blocks(c)[0] for c in C[top+1:]),C[top]['side_length_m']))
