import math
from pyramids.core.loaders import *
from pyramids.bounds.closed_form import *
import pyramids.core.loaders as L
site=L.load_site("giza-khufu"); P=L.load_primitives()
rf=P.ramp_fill_density_kg_m3.central; rw=site.core_density_kg_m3.central; phi=math.radians(P.ramp_angle_of_repose_deg.central); mu=P.masonry_joint_mu.central
print(rf,rw,phi,mu,P.limestone_bearing_mpa.central*.15, P.sledge_mu_k_tafla_sleepers, P.human_sustained_pull_n.central,P.human_sustained_power_w.central)
for z in (28,35,43,58,70,85,97,104,110,117.5,121,127,133,138):
  g=compute_gravity_wall_equilibrium(z,"dressed_stone_retained",rf,rw,phi,mu)
  out=[]
  for s in (.12,.2,.25,.28):
    L_=z/s; wv=2/3*.625*g.actual_wall_base_m*z*L_
    fill=compute_straight_ramp_volume(site,P,z,s,9.0).retained_volume_m3
    out.append(f"{s}: L{L_:.0f} wall{wv/1e3:.0f}k fill9m{fill/1e3:.0f}k")
  print(z,"B%.1f toe%.2f fos%.2f"%(g.actual_wall_base_m,g.toe_bearing_mpa,g.min_fos),*out)
