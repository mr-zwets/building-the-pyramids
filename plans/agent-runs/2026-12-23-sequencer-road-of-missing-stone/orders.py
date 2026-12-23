"""Hand arithmetic for the five orders and for the deck riders. No plan evaluations; uses site data and cited primitives."""
import math
from pyramids.core.loaders import load_site
s=load_site("giza-khufu"); H=146.59; B=230.363; T=14/11; g=9.793
net=.82; C=s.courses
S=lambda z:B*(1-z/H)
V=lambda z:B*B*H/3*(1-(1-z/H)**3)          # gross below z
print("gross share below z:",{z:round(V(z)/V(H),3) for z in(15,29,43,65,80,100,109)})
# order A: steep core first, skirt later. core base b, face 75 deg to height h
for b,ang in((120,75),(100,80)):
    t=math.tan(math.radians(ang)); hx=(B/2-b/2)/(1/T-1/t) # height where core face meets final face
    top=b-2*hx/t; vc=hx/3*(b*b+b*top+top*top); print(f"A core base {b} m at {ang} deg meets the final face at z={hx:.0f} m, side {top:.0f}; core {vc/1e3:.0f}k m3 = {vc/V(H):.2f} of gross below; skirt {(V(hx)-vc)/1e3:.0f}k; terrace at base {(B-b)/2:.0f} m")
# order B: north half first; south half is an open yard, road zigzags on terraces cut in the south face
w=17.5; zt=100
leg=lambda z,pad=10:(S(z)-2*pad)*.10
z=0;n=0
while z<zt and leg(z)>=w*T: z+=leg(z);n+=1
print(f"B zigzag of road {w} m needs {w*T:.1f} m rise per leg; at grade .10 legs overlap above z={z:.0f} m after {n} legs")
notch=lambda w,h,gr:.5*w*w*T*h/gr
print("B notch for w=17.5 m, to 100 m, grade .10: %.0f m3"%notch(17.5,100,.10))
d=B/2; h=100
for gr in(.10,.22): print(f"B road through the open south half to the middle at z={h}: outside height at the base edge {h-gr*d:.0f} m, side area {(h-gr*d)**2/2/gr:.0f} m2; ramp on the finished face {h*h/2*(1/gr-1/T):.0f} m2")
# order D: ring first (crater)
for t in(30,40):
    z=0;v=0;dz=.5
    while S(z)>2*t+12: v+=(S(z)**2-(S(z)-2*t)**2)*dz; z+=dz
    print(f"D ring {t} m thick closes at z={z:.0f} m, holds {v/V(z):.2f} of the stone below; centre left {(V(z)-v)/1e3:.0f}k m3 to come in from above")
# order E: upper stone parked as the ramp
up=sum(c.core_volume_m3 for c in C if c.z_bottom_m>=65)*.92
print("E core above 65 m %.0f m3; ramp 17.5 m wide, grade .22 to 65 m %.0f m3"%(up,65**2/2*(1/.22-1/T)*17.5))
