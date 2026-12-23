"""Hand calculation of the skin-bag stair. No simulator verdicts used, only the site's courses."""
import math
from pyramids.core.loaders import load_site, load_primitives
s=load_site('giza-khufu'); g=9.793; rho=2175.; tb=math.tan(math.radians(s.slope_deg))
STROKE=.28; W_CLEAR=.08; SEAM=.3; WEAR=.5; LEATHER=24e6; ETA=.5; PW=80.; ASIDE=70.; SLIDE=180.; NET=8.5*3600*.85
def bag(m,wx,wy,h,t):
    c=(wx-math.pi*h/2)*(wy-math.pi*h/2); p=m*g/c; sig=p*h/2/t
    return c,p,sig,LEATHER*SEAM*WEAR/sig
def pump_s(m,h,p,crew): return m*g*h*(1+p/2/101325)/ETA/(crew*PW)
for n,m,wx,wy,h,t in [('2.3t block',2300,1.15,1.15,STROKE,.004),('5.0t course 2',5000,1.32,1.32,STROKE,.004),('beam 60t',60e3,1.25,7.5,.25,.008),('beam 72t',72e3,1.25,7.5,.25,.008)]:
    c,p,sg,f=bag(m,wx,wy,h,t); print(f'{n}: contact {c:.2f} m2, p {p/1e3:.0f} kPa, hoop {sg/1e6:.2f} MPa, FoS {f:.2f}; pump {pump_s(m,h,p,4 if m<1e4 else 60):.0f} s')
c,p,_,_=bag(2300,1.15,1.15,STROKE,.004); cyc=5*(pump_s(2300,STROKE,p,4)+ASIDE)+SLIDE
print('double-step cycle s',round(cyc),'-> declared 900')
sup1=[];sup2=[];strokes=0;peak=0;blocks=0;pd=0;notch=0
site_v=s.net_masonry_volume_m3(); vol=sum(c.gross_volume_m3 for c in s.courses); k=site_v/vol
prev=0
for c in s.courses:
    if c.course>195: break
    d=math.sqrt(c.typical_block_mass_kg/(rho*c.height_m)); st=c.height_m/tb; sup1.append(st/d); sup2.append(min(1,2*st/d))
    n=c.gross_volume_m3*k*rho/c.typical_block_mass_kg; steps=math.ceil(c.z_bottom_m/1.4); blocks+=n
    strokes+=n*c.z_bottom_m/STROKE; pd+=n*steps*6*900/.78/NET
print('support single step min/mean %.2f %.2f; double %.2f %.2f'%(min(sup1),sum(sup1)/len(sup1),min(sup2),sum(sup2)/len(sup2)))
print(f'blocks {blocks:,.0f}; strokes {strokes:.3g}; person-days {pd:.3g}')
for yrs in (17.,):
    head=18400; hides=11*head/1e4*365*yrs; print(f'hides from camp meat {hides:,.0f}; strokes needed per hide {strokes/hides:,.0f}')
z=60;per=math.ceil(z/1.4)*6*900/.78/NET; print('staff person-days per block at 60 m',round(per,1),' engine at eta .085:',round(1.7*2300*g*z/.085/(PW*NET),1),' at eta .45:',round(1.7*2300*g*z/.45/(PW*NET),1))
print('FAO-like 250 Wh/day vs engine Wh/day',round(PW*NET/3600))
# granite: one crew set per beam, double steps to height
tot=0
for m in s.megaliths:
    if m.unit_mass_central_kg<25e3: continue
    cc,p,_,_=bag(m.unit_mass_central_kg,m.width_m,m.length_m,.25,.008)
    per=math.ceil(m.elevation_z_m/1.4)*(6*(pump_s(m.unit_mass_central_kg,.25,p,60)+300)+3600)/NET/.78; tot+=m.count*per
print('granite crew-days',round(tot),' years with 3 crew sets',round(tot/3/300,2))
nst=24*105/2; print('stair notch refill m3',round(24*137/1.4*0.5*1.4*1.1*3.0))
