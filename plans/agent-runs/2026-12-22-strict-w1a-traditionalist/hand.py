import math
exec(open("wall.py").read().split("for z in")[0])
t=math.tan(math.radians(site.slope_deg)); th=math.atan(t); rho=2300;g=9.793
print("tan",t)
w=4.4
W=.5*rho*g*w*w*t; h=.65
drive=W*math.sin(th); L=w/math.cos(th)
print("W/m",W,"needed kPa",(1.2-.6/t)*drive/L/1e3,"courses",w*t/h,"load per ledge kN/m",W/(w*t/h)/1e3)
q=W/(w*t/h)
for b in (.05,.1,.15): print("ledge",b,"bearing MPa",q/b/1e6,"shear through course MPa",q/h/1e6)
print("tread available h/tan",h/t)
C=site.courses
for a in (80,): 
  s=C[a].side_length_m; print("collar m3",4*s*.5*w*w*t, 4*s)
for c,gr,k in ((150,.13,0),(202,.14,1)):
  s=C[c-1].side_length_m
  print(c,s,"rise",(gr*4*s if k else gr*(s-8.8)),"need",w*t)
print("zz actual",(C[149].z_top_m-C[80].z_bottom_m)/.13*.5*w*w*t,"charged",(C[149].z_top_m-C[80].z_bottom_m)/.13*.35*w*45)
gw=compute_gravity_wall_equilibrium(C[79].z_top_m,"dressed_stone_retained",rf,rw,phi,mu)
v=compute_straight_ramp_volume(site,P,C[79].z_top_m,.22,39.2).retained_volume_m3
print("lower B",gw.actual_wall_base_m,"solid",v,"walls",2/3*.625*gw.actual_wall_base_m*C[79].z_top_m*C[79].z_top_m/.22)
z=C[163].z_top_m; gw=compute_gravity_wall_equilibrium(z,"dressed_stone_retained",rf,rw,phi,mu)
v=compute_straight_ramp_volume(site,P,z,.28,25).retained_volume_m3
wal=2/3*.625*gw.actual_wall_base_m*z*z/.28
print("full: B",gw.actual_wall_base_m,"walls",wal,"solid prism",v)
vc=site.net_masonry_volume_m3()-sum(c.casing_volume_m3 for c in C)
def yrs(M,F): 
  q=(vc+M)*1.045/(512.4*300); tw=(M/600+(F+M+F)/1200+320*1.045)/300
  return q,tw,q+.65*tw+.69+.35
print("vc",vc,"engine-like",yrs(wal,v),"solid",yrs(v,0))
print("toe solid MPa",rho*g*z/1e6,"EQ0.1g overturn",12.5/(.1*z/2))
fr=sum(c.gross_volume_m3 for c in C[:80])/sum(c.gross_volume_m3 for c in C); print("vol frac C1-80",fr, "C1-150",sum(c.gross_volume_m3 for c in C[:150])/sum(c.gross_volume_m3 for c in C))
mu=.6; print("toe slab: friction needed",math.tan(math.pi/2-th),"FoS",.6*t)
