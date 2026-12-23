"""Write one plan variant. Usage: build.py out.yaml key=value ..."""
import sys,yaml
D=dict(lanesA=3,cA=110,cM=150,cB=186,epoch=4500,climate="green_sahara_wet",nile="year_round_canal",hours=9.0,shifts=1,days=320,wf=25000,benches=3,
 yrs=30.0,drive="direct_haul",bulkeff=0.5,megw=40.0,ropes=8,mropes=48,mrd=0.08,ma=2.5,bulkma=1.0,lub="wetted_tafla_sleepers",avail=0.78,regime="rotating_corvee_plus_pros",cyc=240.0,upw=9.5,midl=2,downB=1)
for a in sys.argv[2:]:
    k,v=a.split("="); D[k]=type(D[k])(v)
A=lambda **k:dict(k)
def na(id,summary,mech,**q):
    base=dict(effective_friction_mu_k=0.18,breakaway_friction_mu_s=0.225,ballast_mode="none",contact_type="flat_sledge",energy_reset_mode="human_reset_paid",safety_factor_min=1.8)
    base.update(q)
    return dict(id=id,category="lifting",summary=summary,physical_mechanism=mech,quantitative_params=base,predicted_traces=TR,reconciliation_notes=RN)
TR=["Rows of paired shallow foot sockets or mudsill beds about 15 m apart along the core faces, repeating every 1.3 m of height (0.9 m above Course 110)",
    "Timber trunnion shafts about 0.24 m thick with greased bearing blocks polished over an arc of about 90 degrees, not a full turn",
    "Toothed timber catch arcs of about 4 m radius and grease residue at the face foot",
    "No ramp footing or ramp debris field beyond the plinth of the monument"]
RN=["No find of this kind is known to the author, but excavation reports were not searched systematically; missing timber is expected, missing socket rows would count against the idea",
    "The era is a free choice made for timber supply; mortar radiocarbon dates and the Merer papyri contradict it"]
def ph(name,a,b,lu,ld,w,ref="resonant_swing_stair"):
    return dict(name=name,course_start=a,course_end=b,edge_type="novel_edge",novel_assumption_ref=ref,
     active_faces=["north","east","south","west"],grade_tan_theta=1.273,lanes_up=lu,lanes_down=ld,lane_width_m=w,corner_turn_pad_m=5.0,
     retaining_wall_type="internal_masonry",lubricant=D["lub"],haul_unit="human_gang",rope_redirection="none",rope_count=D["ropes"],rope_diameter_m=0.06,
     runaway_arrest="ratchet_timber_posts",availability=D["avail"])
P=dict(plan_id="p4-dreamer-resonant-swing-stair",site_id="giza-khufu",mode="mode_b_worldview",worldview_id="W6",
 description="Blocks climb the pyramid on a chain of large timber swings. Two small teams pull in rhythm until the loaded platform swings high enough to rest on the next landing, 1.32 m up, where it is momentarily still and a toothed catch holds it. Larger, gentler swings standing on the working deck lift the granite beams onto each new course. Short levers place the last 16 m. No ramp, no turning wheel for a rope, no counterweight.",
 disputed_assumptions=dict(epoch_bce=D["epoch"],climate_regime=D["climate"],max_duration_years=D["yrs"],peak_workforce=D["wf"],working_days_per_year=D["days"],
  effective_shift_hours=D["hours"],shifts_per_day=D["shifts"],labor_regime=D["regime"],quarry_active_benches=D["benches"],nile_access=D["nile"],stone_form="solid_quarried",
  draft_animals=dict(donkeys=600,oxen=0,elephants=0),allowed_tech_tiers=["old_kingdom_attested","unpreserved_bronze_age_wood_rope"]),
 novel_assumptions=[
  na("resonant_swing_stair","Chain of 4.5 m timber swings pumped in rhythm to 45 degrees, each lifting one block 1.32 m",
   "A platform hangs level from four timber hangers (each backed by two 60 mm ropes) on greased 0.24 m timber trunnions, 4.5 m above the platform. Two teams of 24 (5 t) to 30 (6.34 t) pull alternately on arms 1.2 m from the pivot, adding about 0.02 rad per half swing on average at 5 t, so the swing grows to 45 degrees in about 76 s (35 half swings, time-stepped, journal friction 0.20). The rise is L(1-cos 45)=1.32 m. Peak hanger tension is 1.58 times the weight. Speed is zero at the top of the swing; pawls on a toothed arc hold the platform while the block is slid about 2.6 m sideways and 1.0 m inward on level skids to the next swing, which goes the other way. Adjacent swings alternate and never move together, so one crew serves two. Each frame carries 4.5 t of ballast, normally the waiting blocks. Human muscle supplies all energy; no counterweight.",
   max_payload_kg=6800.0,cycle_time_s=D["cyc"],lane_width_m=15.0,turn_pad_min_m=5.0,mechanical_efficiency=D["bulkeff"],rope_count=D["ropes"],rope_diameter_m=0.06,
   timber_beam_section_m2=0.09,drive_mode=D["drive"],mechanical_advantage=D["bulkma"]),
  na("resonant_swing_stair_small","Smaller 3.0 m swings for the narrow upper courses, each lifting one block of up to 2.1 t 0.88 m",
   "Same action and 45 degree angle with 3.0 m hangers: rise 0.88 m, two teams of 14 pulling 0.9 m from the pivot. With a 1.5 m platform and the sideways offset a line is 9.5 m wide.",
   max_payload_kg=2600.0,cycle_time_s=D["cyc"],lane_width_m=D["upw"],turn_pad_min_m=5.0,mechanical_efficiency=D["bulkeff"],rope_count=D["ropes"],rope_diameter_m=0.06,
   timber_beam_section_m2=0.09,drive_mode=D["drive"],mechanical_advantage=D["bulkma"]),
  na("resonant_beam_swing","10 m swings on the working deck, pumped to 20 degrees, raising each granite beam 0.60 m at a time as the courses rise",
   "Same action at small angle: 10 m hangers, 20 degree swing, rise 0.60 m, peak tension 1.13 times the weight, two teams of 200 to 240 pulling 3 m from the pivot for about 45 s per stage. Trunnions 0.24 m on greased acacia blocks carried by masonry-footed frames. The beams never travel up the face: they wait on the open working deck and are lifted onto each new course as it is finished. The simulator has no such mode; it is charged as a lift along the 51.8 degree face.",
   max_payload_kg=75000.0,cycle_time_s=1800.0,lane_width_m=D["megw"],turn_pad_min_m=10.0,mechanical_efficiency=0.7,rope_count=D["mropes"],rope_diameter_m=D["mrd"],
   timber_beam_section_m2=0.20,drive_mode="gantry_crane",mechanical_advantage=D["ma"])],
 lifting_phases=[ph("swing-stair-lower",1,D["cA"],D["lanesA"],1,15.0),ph("swing-stair-middle",D["cA"]+1,D["cM"],D["midl"],1,D["upw"],"resonant_swing_stair_small"),ph("swing-stair-upper",D["cM"]+1,D["cB"],1,D["downB"],D["upw"],"resonant_swing_stair_small"),
  dict(name="summit-levers",course_start=D["cB"]+1,course_end=210,edge_type="lever_tier",active_faces=["north","east","south","west"],grade_tan_theta=1.273,lanes_up=1,lanes_down=1,lane_width_m=3.0,retaining_wall_type="internal_masonry",runaway_arrest="ratchet_timber_posts")],
 megalith_plan=dict(delivery_mechanism="novel_edge",handover_elevation_m=0.0,final_lift_mechanism="novel_edge",novel_assumption_ref="resonant_beam_swing",grade_tan_theta=1.273,
  corridor_width_m=D["megw"],has_90deg_turns=False,rope_redirection="none",rope_count=D["mropes"],rope_diameter_m=D["mrd"],haul_unit="human_gang",runaway_arrest="ratchet_timber_posts"),
 surveying_and_finishing=dict(corners_kept_exposed=4))
if D["cM"]<=D["cA"]: P["lifting_phases"].pop(1)
yaml.safe_dump(P,open(sys.argv[1],"w"),sort_keys=False,width=110)
