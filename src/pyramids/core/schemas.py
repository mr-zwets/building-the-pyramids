"""Strict SI-unit Pydantic schemas matching docs/plan-schema-and-agent-protocol.md."""

from __future__ import annotations

import math
import re
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from pyramids.core.conditions import Condition


class SourceTier(StrEnum):
    T1 = "T1"  # Direct physical measurement
    T2 = "T2"  # Contemporary primary artifact or text
    T3 = "T3"  # Experimental or physical primitive
    T4 = "T4"  # Interpretive, secondary, or speculative claim


class LockStatus(StrEnum):
    LOCKED_UNDISPUTED = "LOCKED_UNDISPUTED"
    BOUNDED_ESTIMATE = "BOUNDED_ESTIMATE"
    DISPUTED_FREE = "DISPUTED_FREE"


class GateStatus(StrEnum):
    PASS = "PASS"
    MARGINAL = "MARGINAL"
    HARD_FAIL = "HARD_FAIL"


class ConcordanceCategory(StrEnum):
    ATTESTED = "ATTESTED"
    NOVEL_COMPATIBLE = "NOVEL_COMPATIBLE"
    TENSIONED = "TENSIONED"


class EdgeType(StrEnum):
    STRAIGHT_RAMP = "straight_ramp"
    SPIRAL_RAMP = "spiral_ramp"
    ZIGZAG_RAMP = "zigzag_ramp"
    HATNUB_RAMP = "hatnub_ramp"
    INTERNAL_RAMP = "internal_ramp"
    INTEGRATED_EDGE_RAMP = "integrated_edge_ramp"
    COUNTERWEIGHT = "counterweight"
    FLANK_TRACK = "flank_track"
    WATER_LOCK = "water_lock"
    LEVER_TIER = "lever_tier"
    ROLLING_CRADLE = "rolling_cradle"
    NOVEL_EDGE = "novel_edge"


CornerLiteral = Literal["low", "central", "high", "optimistic", "pessimistic"]


class BoundedValue(BaseModel):
    """Physical or experimental quantity with explicit [low, central, high] bounds."""

    model_config = ConfigDict(frozen=True)

    low: float
    central: float
    high: float
    unit: str
    source_id: str
    tier: SourceTier
    lock_status: LockStatus = LockStatus.BOUNDED_ESTIMATE
    adverse_direction: Literal["low", "high", "neutral"] = "neutral"
    notes: str = ""

    @model_validator(mode="after")
    def _validate_order(self) -> BoundedValue:
        if not (self.low <= self.central <= self.high):
            raise ValueError(
                f"BoundedValue requires low <= central <= high, got [{self.low}, {self.central}, {self.high}]"
            )
        return self

    def pick(self, corner: CornerLiteral = "central") -> float:
        if corner == "low":
            return self.low
        if corner == "high":
            return self.high
        if corner == "pessimistic":
            if self.adverse_direction == "high":
                return self.high
            if self.adverse_direction == "low":
                return self.low
            return self.central
        if corner == "optimistic":
            if self.adverse_direction == "high":
                return self.low
            if self.adverse_direction == "low":
                return self.high
            return self.central
        return self.central


class CourseSpec(BaseModel):
    """Single masonry course in a monument's vertical discretization (all SI)."""

    model_config = ConfigDict(frozen=True)

    course: int = Field(ge=1)
    height_m: float = Field(gt=0)
    z_bottom_m: float = Field(ge=0)
    z_top_m: float = Field(gt=0)
    side_length_m: float = Field(gt=0)
    area_m2: float = Field(gt=0)
    gross_volume_m3: float = Field(gt=0)
    casing_volume_m3: float = Field(ge=0)
    core_volume_m3: float = Field(ge=0)
    typical_block_mass_kg: float = Field(gt=0)
    typical_block_length_m: float = Field(default=2.2, gt=0)
    typical_block_width_m: float | None = Field(default=None, gt=0)  # empty unless the site gives one
    course_slope_deg: float | None = Field(default=None, gt=0, le=90)

    @property
    def turning_width_m(self) -> float:
        """Block width used for turning space; 1.30 m (no source) where the site gives none."""
        return self.typical_block_width_m or 1.3

    def block_depth_m(self, density_kg_m3: float) -> float:
        """Depth of a block into the step: the site's own width, else a square block of this mass and height."""
        if self.typical_block_width_m is not None:
            return self.typical_block_width_m
        return math.sqrt(self.typical_block_mass_kg / (density_kg_m3 * self.height_m))


class MegalithElement(BaseModel):
    """Heavy precision element that must pass the megalithic gauntlet."""

    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    lithology: str
    elevation_z_m: float = Field(ge=0)
    count: int = Field(ge=1)
    unit_mass_low_kg: float = Field(gt=0)
    unit_mass_central_kg: float = Field(gt=0)
    unit_mass_high_kg: float = Field(gt=0)
    length_m: float = Field(gt=0)
    width_m: float = Field(gt=0)
    height_m: float = Field(gt=0)
    clear_span_m: float = Field(ge=0)
    enclosing_course_min: int = Field(ge=1)
    enclosing_course_max: int | None = Field(default=None, ge=1)
    dressed_face_fraction: float = Field(default=1.0, gt=0.0, le=1.0)
    saw_fraction: float = Field(default=0.35, ge=0.0, le=1.0)
    dressing_depth_cm: float = Field(default=3.0, gt=0.0, le=20.0)
    dressed_top_down_after_placement: bool = False
    source_id: str


class QuarrySpec(BaseModel):
    """Stone quarry source with horizontal distance and elevation delta to base z=0."""

    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    lithology: str
    distance_m: float = Field(gt=0)
    elevation_below_base_m: float  # positive means quarry/harbor sits below pyramid z=0
    transport_mode: Literal["overland", "river_plus_escarpment", "overland_desert"]
    max_working_face_m: float = Field(gt=0)
    source_id: str
    # Measured extent, where known: lets G7 check stone supply and ramps that stand on the quarry
    near_edge_from_base_m: BoundedValue | None = None
    rock_volume_m3: BoundedValue | None = None
    ramp_setback_m: BoundedValue | None = None
    mean_depth_m: float = Field(default=0.0, ge=0.0)
    north_south_extent_m: float = Field(default=0.0, ge=0.0)


class PlateauBoundary(BaseModel):
    """Topographical boundaries and spoil-disposal sinks around the monument."""

    model_config = ConfigDict(frozen=True)

    base_elevation_asl_m: float
    nile_floodplain_asl_m: float
    max_ramp_run_by_face_m: dict[Literal["north", "east", "south", "west"], float]
    spoil_sinks_m3: dict[str, float]
    source_id: str


class SubterraneanSpec(BaseModel):
    """Bounded T1 subterranean rock-cut & bedrock-leveling specification (explicitly brackets unmapped scope)."""

    model_config = ConfigDict(frozen=True)

    mapped_tunnel_length_m: BoundedValue
    tunnel_cross_section_m2: float = Field(gt=0.3)
    parallel_access_headings: int = Field(default=1, ge=1)
    cavern_volume_m3: BoundedValue
    perimeter_leveling_volume_m3: BoundedValue
    max_cavern_span_m: float = Field(gt=0.5)
    crown_pillar_depth_m: float = Field(gt=1.0)
    seal_course: int | None = None
    source_id: str = ""
    notes: str = ""


class SiteDossier(BaseModel):
    """Immutable physical target specification for a monumental site."""

    model_config = ConfigDict(frozen=True)

    site_id: str
    name: str
    base_side_m: float = Field(gt=0)
    original_height_m: float = Field(gt=0)
    slope_deg: float = Field(gt=0, lt=90)
    stepped_terraces: bool = (
        False  # metres-wide horizontal terraces (Djoser), not a plane or fine-stepped face
    )
    orientation_error_arcmin: float = Field(ge=0)
    base_leveling_spread_m: float = Field(ge=0)
    gross_volume_m3: float = Field(gt=0)
    bedrock_volume_fraction: BoundedValue
    internal_void_and_porosity_fraction: BoundedValue
    core_density_kg_m3: BoundedValue
    casing_density_kg_m3: BoundedValue
    granite_density_kg_m3: BoundedValue
    courses: list[CourseSpec]
    megaliths: list[MegalithElement]
    quarries: list[QuarrySpec]
    plateau: PlateauBoundary
    grand_gallery_z_range_m: tuple[float, float] = (21.0, 43.0)
    grand_gallery_length_m: float = 46.7
    grand_gallery_width_m: float = 2.09
    has_grand_gallery: bool = True
    bedrock_knoll_max_z_m: float = 14.0
    regional_copper_annual_ceiling_t: float = 8.5
    regional_copper_stockpile_t: float = 35.0
    regional_timber_ceiling_arid_m3: float = 35000.0
    regional_fuel_ceiling_arid_kt: float = 140.0
    regional_forage_ceiling_kt: float = 15.0
    subterranean_works: SubterraneanSpec | None = None

    def net_masonry_volume_m3(
        self,
        bedrock_corner: CornerLiteral = "central",
        void_corner: CornerLiteral = "central",
    ) -> float:
        f_bed = self.bedrock_volume_fraction.pick(bedrock_corner)
        f_void = self.internal_void_and_porosity_fraction.pick(void_corner)
        return self.gross_volume_m3 * (1.0 - f_bed - f_void)

    def deck_side_m(self, z_m: float) -> float:
        if z_m >= self.original_height_m:
            return 0.0
        if self.courses:
            for c in self.courses:
                if c.z_bottom_m <= z_m <= c.z_top_m + 1e-6:
                    return c.side_length_m
            if z_m <= self.courses[0].z_bottom_m:
                return self.courses[0].side_length_m
            return self.courses[-1].side_length_m
        return self.base_side_m * max(0.0, 1.0 - z_m / self.original_height_m)

    def deck_area_m2(self, z_m: float) -> float:
        s = self.deck_side_m(z_m)
        return s * s


class EngineConstantSet(BaseModel):
    """Uncited engine judgement constants migrated out of the Engine 1 gates / supply.py (v4.0, commit A).

    Loaded from evidence/engine-constants.yaml. Each `central` equals the former hardcoded literal;
    `low` / `high` are placeholder bands, not sourced ranges (see docs/contested-constants.md).
    """

    model_config = ConfigDict(frozen=True)

    rope_diameter_cap_m: BoundedValue
    rope_splice_efficiency: BoundedValue
    rope_bend_efficiency_redirected: BoundedValue
    rope_bend_efficiency_straight: BoundedValue
    rope_wear_efficiency: BoundedValue
    summit_cap_height_frac: BoundedValue
    summit_min_step_width_m: BoundedValue
    hatnub_max_grade: BoundedValue
    ier_min_vertical_pitch_m: BoundedValue
    hauler_file_pitch_m: BoundedValue
    megalith_haulers_per_file: BoundedValue
    sheave_min_pitch_m: BoundedValue
    gallery_sheave_width_frac: BoundedValue
    shift_productive_frac_1shift: BoundedValue
    shift_productive_frac_2shift: BoundedValue
    two_shift_daily_multiplier: BoundedValue
    pace_reference_mu_k: BoundedValue
    earthwork_loose_m3_per_worker_day: BoundedValue
    earthwork_masonry_m3_per_worker_day: BoundedValue
    lever_step_cycle_s: BoundedValue
    earthwork_crew_frac: BoundedValue
    earthwork_m2_per_worker: BoundedValue
    stack_workforce_frac: BoundedValue
    temp_finish_serial_frac: BoundedValue
    quarrymen_per_m_face: BoundedValue
    extra_bench_face_gain: BoundedValue
    camp_support_ratio: BoundedValue
    quarry_haul_overhead: BoundedValue
    ramp_safety_buffer_m: BoundedValue
    ramp_turn_90_dwell_s: BoundedValue
    ramp_turn_180_dwell_s: BoundedValue
    internal_tunnel_dwell_s: BoundedValue
    hauler_rank_pitch_m: BoundedValue
    hauler_body_mass_kg: BoundedValue
    sledge_length_m: BoundedValue
    turn_box_margin_m: BoundedValue
    solid_ramp_batter: BoundedValue
    empty_return_gap_m: BoundedValue
    levelling_delay_share: BoundedValue
    empty_turn_share: BoundedValue
    walk_back_speed_m_s: BoundedValue
    max_haul_speed_m_s: BoundedValue
    quarry_level_width_m: BoundedValue
    quarry_level_height_m: BoundedValue
    rolling_stage_m: BoundedValue
    rolling_reset_s: BoundedValue
    rolling_fit_person_s: BoundedValue
    rising_beam_setting_days: BoundedValue


class PrimitiveSet(BaseModel):
    """Cited [low, central, high] physical, material, and biological primitives (T3)."""

    model_config = ConfigDict(frozen=True)

    gravity_m_s2: BoundedValue
    ramp_angle_of_repose_deg: BoundedValue
    ramp_fill_density_kg_m3: BoundedValue
    sledge_mu_k_dry_sand: BoundedValue
    sledge_mu_k_ground: BoundedValue
    timber_mu_k_dry: BoundedValue
    timber_mu_k_greased: BoundedValue
    roller_mu_on_rails: BoundedValue
    roller_mu_on_ground: BoundedValue
    roller_mu_ramp: BoundedValue
    rolling_block_mu: BoundedValue
    sledge_mu_k_wet_sand: BoundedValue
    sledge_mu_k_tafla_sleepers: BoundedValue
    static_breakaway_ratio: BoundedValue  # mu_s / mu_k
    dynamic_surge_factor: BoundedValue
    human_sustained_pull_n: BoundedValue
    human_peak_pull_n: BoundedValue
    human_body_space_m2: BoundedValue
    human_sustained_power_w: BoundedValue
    human_kcal_per_day: BoundedValue
    human_water_l_per_day: BoundedValue
    ox_sustained_pull_n: BoundedValue
    ox_fodder_kg_per_day: BoundedValue
    ox_water_l_per_day: BoundedValue
    elephant_sustained_pull_n: BoundedValue
    elephant_forage_kg_per_day: BoundedValue
    elephant_water_l_per_day: BoundedValue
    rope_tensile_mpa: BoundedValue
    rope_thickest_find_m: BoundedValue  # label only (concordance), never a gate limit
    rope_capstan_mu_fixed_wood: BoundedValue
    rope_sheave_efficiency: BoundedValue
    cedar_bending_mpa: BoundedValue
    cedar_perp_bearing_mpa: BoundedValue
    acacia_bearing_mpa: BoundedValue
    acacia_perp_bearing_mpa: BoundedValue
    limestone_bearing_mpa: BoundedValue
    masonry_joint_mu: BoundedValue
    rubble_ramp_cohesion_pa: BoundedValue
    rubble_ramp_stone_fraction: BoundedValue
    granite_flexural_tensile_mpa: BoundedValue
    water_density_kg_m3: BoundedValue
    karst_seepage_m3_per_m2_day: BoundedValue
    copper_saw_granite_cm3_per_hr: BoundedValue
    copper_loss_g_per_cm3_granite: BoundedValue
    dolerite_pound_granite_cm3_per_hr: BoundedValue
    limestone_quarry_m3_per_worker_day: BoundedValue
    engine: EngineConstantSet  # uncited engine judgement constants (evidence/engine-constants.yaml)


class DraftAnimalConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    donkeys: int = Field(default=0, ge=0)
    oxen: int = Field(default=0, ge=0)
    elephants: int = Field(default=0, ge=0)


class DisputedAssumptions(BaseModel):
    """The 8 explicitly disputed axes from docs/scenarios.md."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    epoch_bce: int = Field(
        default=2560, ge=-2000, le=15000
    )  # Negative values represent CE (e.g., -30 = 30 CE)
    climate_regime: Literal["late_ahp_arid", "green_sahara_wet"] = "late_ahp_arid"
    max_duration_years: float = Field(default=27.0, gt=0, le=500.0)
    peak_workforce: int = Field(default=25000, ge=100, le=500000)
    working_days_per_year: int = Field(default=300, ge=60, le=365)
    effective_shift_hours: float = Field(default=8.5, gt=1.0, le=16.0)
    shifts_per_day: int = Field(default=1, ge=1, le=2)
    labor_regime: Literal["permanent_professionals", "rotating_corvee_plus_pros", "coerced_slaves"] = (
        "rotating_corvee_plus_pros"
    )
    quarry_active_benches: int = Field(default=2, ge=1, le=5)
    nile_access: Literal["khufu_branch_seasonal", "year_round_canal", "green_sahara_catchment"] = (
        "khufu_branch_seasonal"
    )
    stone_form: Literal["solid_quarried", "partial_cast_core", "full_cast_limestone"] = "solid_quarried"
    draft_animals: DraftAnimalConfig = Field(default_factory=DraftAnimalConfig)
    allowed_tech_tiers: list[
        Literal[
            "old_kingdom_attested",
            "unpreserved_bronze_age_wood_rope",
            "hydraulic_internal",
            "hardened_alloy_mechanical",
            "novel_stone_manipulation",
        ]
    ] = Field(default=["old_kingdom_attested"])


class NovelAssumptionParams(BaseModel):
    """Concrete physical parameters required for any NovelAssumption (zero magic cheats)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_payload_kg: float = Field(gt=0)
    effective_friction_mu_k: float = Field(ge=0.005, le=1.0)
    breakaway_friction_mu_s: float = Field(ge=0.005, le=1.2)
    cycle_time_s: float = Field(gt=0)
    cycle_rise_m: float | None = Field(default=None, gt=0)  # how far one cycle lifts; None: the whole way
    lane_width_m: float = Field(gt=0.5)
    turn_pad_min_m: float = Field(gt=0.5)
    mechanical_efficiency: float = Field(gt=0.0, le=1.0)
    safety_factor_min: float = Field(ge=1.2)
    rope_count: int = Field(default=4, ge=1)
    rope_diameter_m: float = Field(default=0.05, gt=0.005)
    timber_beam_section_m2: float = Field(default=0.09, gt=0.001)
    # All timber for one line of machines, replacements included. Without it a flat 2,800 m3 is billed.
    timber_m3_per_line: float | None = Field(default=None, ge=50.0)
    drive_mode: Literal[
        "direct_haul",
        "counterweight_funicular",
        "gantry_crane",
        "capstan_winch",
        "lever_inching",
        "rise_with_building",  # granite only: levered up on packing after each course (v4.29)
    ] = "direct_haul"
    parallel_crews: int = Field(default=1, ge=1)  # rise_with_building only
    ballast_mode: Literal["none", "living_climbers", "carried_ballast", "gravity_water"] = "none"
    contact_type: Literal["flat_sledge", "wood_rollers", "iron_wheels"] = "flat_sledge"
    mechanical_advantage: float = Field(default=1.0, ge=1.0, le=24.0)
    energy_reset_mode: Literal[
        "human_reset_paid",
        "rubble_gravity_recycled",
        "water_pumped_paid",
        "green_sahara_gravity_catchment",
        "external_fuel_paid",
    ] = "human_reset_paid"


class NovelAssumption(BaseModel):
    """Explicitly declared unconventional or agent-invented assumption."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    category: Literal["lifting", "cutting", "material", "power", "fauna", "climate", "other"]
    summary: str
    physical_mechanism: str
    quantitative_params: NovelAssumptionParams
    predicted_traces: list[str] = Field(min_length=1)
    reconciliation_notes: list[str] = Field(default_factory=list)


def _check_haul_unit(where: str, haul_unit: str, edge_type: EdgeType) -> None:
    """Water or a counterweight can only move blocks where the plan has such a device."""
    allowed = {
        "buoyancy": (EdgeType.WATER_LOCK, EdgeType.NOVEL_EDGE),
        "counterweight": (EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE),
    }.get(haul_unit)
    if allowed is not None and edge_type not in allowed:
        raise ValueError(f"{where}: haul_unit {haul_unit} cannot move blocks on a {edge_type.value}")


class LiftingPhase(BaseModel):
    """One elevation-band lifting regime using the unified TransportEdge contract."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    course_start: int = Field(ge=1)
    course_end: int = Field(ge=1)
    edge_type: EdgeType
    novel_assumption_ref: str | None = None
    active_faces: list[Literal["north", "east", "south", "west"]] = Field(default=["south"])
    grade_tan_theta: float = Field(default=0.085, gt=0.0, le=2.0)
    lanes_up: int = Field(default=2, ge=1)
    lanes_down: int = Field(default=1, ge=0)
    lane_width_m: float = Field(default=3.5, gt=0.5)
    corner_turn_pad_m: float = Field(default=5.0, gt=0.5)
    retaining_wall_type: Literal[
        "none_unretained",
        "tafla_mudbrick_cellular",
        "dressed_stone_retained",
        "internal_masonry",
        "rubble_clay_embankment",
    ] = "tafla_mudbrick_cellular"
    # rolling_block: quarter circles of wood round the block, rope over the top (v4.29)
    lubricant: Literal[
        "dry_sand", "wetted_sand", "wetted_tafla_sleepers", "rolling_wood", "rolling_block"
    ] = "wetted_tafla_sleepers"
    haul_unit: Literal["human_gang", "oxen_team", "elephant_team", "counterweight", "buoyancy"] = "human_gang"
    rope_redirection: Literal["none", "fixed_wood_bollard", "rotating_sheave"] = "none"
    rope_count: int = Field(default=4, ge=1)
    rope_diameter_m: float = Field(default=0.05, gt=0.005)
    runaway_arrest: Literal["none", "bollard_chock_stations", "ratchet_timber_posts"] = (
        "bollard_chock_stations"
    )
    recycle_into_upper_core_fraction: float = Field(default=0.0, ge=0.0, le=0.95)
    spoil_sink: str | None = None  # empty: the largest one of the site
    water_shaft_lined: bool = False
    water_source: Literal["nile_manual_lift", "green_sahara_catchment"] = "nile_manual_lift"
    parallel_tracks_per_face: int = Field(default=1, ge=1)
    availability: float = Field(default=0.90, gt=0.1, le=1.0)  # MTBF / (MTBF + MTTR)
    # Shear resistance per unit area where a clinging ramp bears on the sloping pyramid face (stepped
    # seating, keyed header stones). Zero means friction only. Must be declared with its mechanism.
    face_interface_cohesion_pa: float = Field(default=0.0, ge=0.0, le=200_000.0)
    face_interface_mechanism: str = ""
    # A winding ramp of rubble that leans on the pyramid but stands on the ground. ``active_faces`` then gives its
    # sides in the order of travel (v4.24)
    stands_on_ground: bool = False
    # What holds a block on a step too shallow for it while levers raise it (cribbing, staging). Levers only.
    step_staging: str = ""

    @model_validator(mode="after")
    def _validate_courses(self) -> LiftingPhase:
        if self.course_end < self.course_start:
            raise ValueError(
                f"LiftingPhase {self.name}: course_end ({self.course_end}) "
                f"< course_start ({self.course_start})"
            )
        if self.edge_type == EdgeType.NOVEL_EDGE and not self.novel_assumption_ref:
            raise ValueError(f"LiftingPhase {self.name}: novel_edge requires novel_assumption_ref")
        _check_haul_unit(f"LiftingPhase {self.name}", self.haul_unit, self.edge_type)
        if self.lubricant == "rolling_block" and (
            self.edge_type not in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
            or self.haul_unit != "human_gang"
        ):
            raise ValueError(
                f"LiftingPhase {self.name}: rolling_block needs people on a straight ramp (no trial of turning)"
            )
        if self.face_interface_cohesion_pa > 0.0 and not self.face_interface_mechanism.strip():
            raise ValueError(
                f"LiftingPhase {self.name}: face_interface_cohesion_pa requires face_interface_mechanism"
            )
        if self.stands_on_ground and (
            self.edge_type != EdgeType.SPIRAL_RAMP
            or self.retaining_wall_type != "rubble_clay_embankment"
            or self.parallel_tracks_per_face != 1
        ):
            raise ValueError(
                f"LiftingPhase {self.name}: stands_on_ground needs a spiral_ramp of rubble_clay_embankment "
                f"with one road"
            )
        if self.retaining_wall_type == "rubble_clay_embankment":
            if (
                self.edge_type not in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
                and not self.stands_on_ground
            ):
                raise ValueError(
                    f"LiftingPhase {self.name}: rubble_clay_embankment needs a ramp on the ground"
                )
            if self.recycle_into_upper_core_fraction > 0.0:
                raise ValueError(f"LiftingPhase {self.name}: rubble cannot be reused as core blocks")
        return self


class MegalithPlan(BaseModel):
    """Dedicated plan for the 43 Aswan granite beams (25-70 t at 43-65 m) and chevrons."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    delivery_mechanism: EdgeType = EdgeType.STRAIGHT_RAMP
    handover_elevation_m: float = Field(default=49.0, ge=0.0)
    final_lift_mechanism: EdgeType = EdgeType.STRAIGHT_RAMP
    grade_tan_theta: float = Field(default=0.08, ge=-0.15, le=1.5)
    corridor_width_m: float = Field(default=6.0, gt=1.0)
    has_90deg_turns: bool = False
    turn_pad_width_m: float = Field(default=10.0, gt=1.0)
    rope_redirection: Literal["none", "fixed_wood_bollard", "rotating_sheave"] = "none"
    rope_count: int = Field(default=16, ge=1)
    rope_diameter_m: float = Field(default=0.07, gt=0.01)
    lubricant: Literal["dry_sand", "wetted_sand", "wetted_tafla_sleepers", "rolling_wood"] = (
        "wetted_tafla_sleepers"
    )
    haul_unit: Literal["human_gang", "oxen_team", "elephant_team", "counterweight", "buoyancy"] = "human_gang"
    burst_heave_and_chock: bool = False
    runaway_arrest: Literal["none", "bollard_chock_stations", "ratchet_timber_posts"] = (
        "bollard_chock_stations"
    )
    bridging_over_grand_gallery: bool = True
    novel_assumption_ref: str | None = None

    @model_validator(mode="after")
    def _validate_lift(self) -> MegalithPlan:
        if self.final_lift_mechanism == EdgeType.NOVEL_EDGE and not self.novel_assumption_ref:
            raise ValueError("MegalithPlan: novel_edge requires novel_assumption_ref")
        _check_haul_unit("MegalithPlan", self.haul_unit, self.final_lift_mechanism)
        return self


class SurveyingAndFinishing(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    corners_kept_exposed: int = Field(default=3, ge=0, le=4)
    has_internal_or_notched_sightlines: bool = False
    casing_sequence: Literal[
        "casing_first_rough_boss_top_down_dress", "pre_dressed_placement", "scaffold_casing_last"
    ] = "casing_first_rough_boss_top_down_dress"


class SubterraneanPlan(BaseModel):
    """Optional plan-level underground engineering strategy evaluated when Gate G8 is toggled ON."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    excavation_method: Literal["blind_tunnel", "cut_and_cover_trench", "fire_setting_spalling"] = (
        "blind_tunnel"
    )
    ventilation_strategy: Literal["natural_draft", "forced_bellows_duct", "return_vent_shafts"] = (
        "natural_draft"
    )
    extra_vent_shafts: int = Field(default=0, ge=0, le=32)
    drifts_per_shaft: int = Field(default=1, ge=1, le=3)
    dewatering_method: Literal["none", "bucket_brigade", "rope_hoist_water_bags", "shaduf_staged_lift"] = (
        "bucket_brigade"
    )
    reuse_leveling_spoil_fraction: float = Field(default=0.0, ge=0.0, le=0.45)


class ConstructionPlan(BaseModel):
    """Declarative candidate engineering design evaluated by Engine 1 & Engine 2."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    plan_id: str
    site_id: str = "giza-khufu"
    mode: Literal["mode_a_sandbox", "mode_b_worldview"] = "mode_a_sandbox"
    worldview_id: str | None = None
    description: str = ""
    disputed_assumptions: DisputedAssumptions = Field(default_factory=DisputedAssumptions)
    novel_assumptions: list[NovelAssumption] = Field(default_factory=list)
    lifting_phases: list[LiftingPhase] = Field(min_length=1)
    megalith_plan: MegalithPlan = Field(default_factory=MegalithPlan)
    surveying_and_finishing: SurveyingAndFinishing = Field(default_factory=SurveyingAndFinishing)
    subterranean_plan: SubterraneanPlan = Field(default_factory=SubterraneanPlan)

    @field_validator("lifting_phases")
    @classmethod
    def _sort_phases(cls, phases: list[LiftingPhase]) -> list[LiftingPhase]:
        names = [p.name for p in phases]
        if len(set(names)) < len(names):
            raise ValueError("lifting_phases: every phase needs its own name")
        return sorted(phases, key=lambda p: p.course_start)

    @model_validator(mode="after")
    def _validate_refs(self) -> ConstructionPlan:
        known = {na.id for na in self.novel_assumptions}
        refs = {p.novel_assumption_ref for p in self.lifting_phases} | {
            self.megalith_plan.novel_assumption_ref
        }
        unknown = sorted(r for r in refs if r is not None and r not in known)
        if unknown:
            raise ValueError(f"unknown novel_assumption_ref: {', '.join(unknown)}")
        mp = self.megalith_plan
        for where, unit, edge, ref in [
            (p.name, p.haul_unit, p.edge_type, p.novel_assumption_ref) for p in self.lifting_phases
        ] + [("MegalithPlan", mp.haul_unit, mp.final_lift_mechanism, mp.novel_assumption_ref)]:
            if edge != EdgeType.NOVEL_EDGE or ref is None or unit not in ("counterweight", "buoyancy"):
                continue
            q = self.get_novel_assumption(ref).quantitative_params
            if unit == "counterweight" and q.drive_mode != "counterweight_funicular":
                raise ValueError(f"{where}: haul_unit counterweight needs drive_mode counterweight_funicular")
            if unit == "buoyancy" and q.ballast_mode != "gravity_water":
                raise ValueError(f"{where}: haul_unit buoyancy needs ballast_mode gravity_water")
        return self

    def get_novel_assumption(self, ref_id: str) -> NovelAssumption:
        for na in self.novel_assumptions:
            if na.id == ref_id:
                return na
        raise KeyError(f"Unknown novel_assumption_ref: {ref_id}")

    @property
    def granite_rises_with_building(self) -> bool:
        """The granite is levered up on packing after each course (v4.29)."""
        ref = self.megalith_plan.novel_assumption_ref
        if ref is None:
            return False
        return self.get_novel_assumption(ref).quantitative_params.drive_mode == "rise_with_building"


class WorldviewPreset(BaseModel):
    """Frozen disputed-assumption bundle for Mode B evaluation."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    worldview_id: str
    name: str
    description: str
    disputed_assumptions: DisputedAssumptions
    allow_novel_assumptions: bool = False


class SimulatorConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    supply_mode: Literal["infinite_base", "coupled"] = "infinite_base"
    primitive_corner: CornerLiteral = "central"
    bedrock_corner: CornerLiteral = "central"
    run_micro_des: bool = False
    micro_des_courses: list[int] | None = None
    stochastic_runs: int = Field(default=0, ge=0)
    seed: int = 42
    include_subterranean_works: bool = False
    subterranean_volume_scale: float = Field(default=1.0, gt=0.1, le=20.0)
    subterranean_depth_override_m: float | None = Field(default=None, gt=2.0, le=150.0)


class SubterraneanAudit(BaseModel):
    """Optional Gate G8 v3.0 audit: O2/CO2 gas limits, karst dewatering, roof delamination, muck hoisting & G7 coupling."""

    model_config = ConfigDict(frozen=True)

    excavation_method: str
    ventilation_strategy: str
    tunnel_volume_m3: float
    cavern_volume_m3: float
    vent_shaft_volume_m3: float
    perimeter_leveling_volume_m3: float
    reused_leveling_spoil_m3: float
    total_subterranean_excavation_m3: float
    volume_scale_applied: float
    effective_depth_m: float
    cavern_floor_asl_m: float
    flood_water_table_asl_m: float
    karst_seepage_m3_per_day: float
    dewatering_workers: int
    effective_blind_heading_m: float
    o2_lamp_endurance_hours: float
    ventilation_efficiency: float
    muck_lift_energy_mj: float
    dewatering_lift_energy_mj: float
    subterranean_timber_m3: float
    tunnel_excavation_years: float
    cavern_excavation_years: float
    leveling_prep_years: float
    total_subterranean_years: float
    critical_path_delay_years: float
    crown_overburden_mpa: float
    crown_pillar_fos: float
    roof_delamination_mpa: float
    roof_delamination_fos: float
    subterranean_copper_tonnes: float
    subterranean_lamp_oil_wood_eq_kt: float
    subterranean_fire_fuel_kt: float
    peak_underground_workers: int
    governing_underground_constraint: str


class CourseDesDetail(BaseModel):
    model_config = ConfigDict(frozen=True)

    course: int
    elevation_m: float
    edge_type: str
    blocks_placed_2d: int
    queue_utilization: float
    mean_wait_to_service_ratio: float
    corner_clearance_m: float
    deadlocked: bool


class MicroDesAudit(BaseModel):
    model_config = ConfigDict(frozen=True)

    courses_checked: list[int]
    deadlocks_detected: int
    max_queue_utilization: float
    worst_course: int
    mean_wait_to_service_ratio: float
    congestion_penalty_applied: float
    min_corner_clearance_m: float
    course_details: list[CourseDesDetail]


class StochasticSummary(BaseModel):
    model_config = ConfigDict(frozen=True)

    runs: int
    seed: int
    p50_years: float
    p90_years: float
    p99_years: float
    on_time_probability: float


class Engine2Report(BaseModel):
    """Coupled upstream supply, consumables, labor regime, and 365-day fauna ledger (Phase 3)."""

    model_config = ConfigDict(frozen=True)

    quarry_core_m3_per_day: float
    quarry_constrained_years: float
    is_quarry_bound: bool
    bulk_years_in_course_order: float = 0.0
    coupled_total_years: float = 0.0
    tura_barge_crews_required: int
    tura_barge_years: float
    granite_cutting_worker_years: float
    granite_prep_years: float = 0.0
    granite_stall_years: float = 0.0
    mortar_total_kt: float
    mortar_kiln_fuel_kt: float
    camp_and_forging_fuel_kt: float = 0.0
    total_biomass_fuel_kt: float = 0.0
    copper_abrasion_loss_tonnes: float
    annual_copper_loss_tonnes: float = 0.0
    peak_annual_copper_loss_tonnes: float = 0.0
    copper_budget_limit_tonnes: float = 0.0
    timber_m3_required: float = 0.0
    rope_wear_tonnes: float = 0.0
    ramp_masonry_volume_m3: float = 0.0
    earthworks_workers: int = 0
    daily_total_water_m3: float = 0.0
    harbor_phyle_equivalents: float = 0.0
    # People on site at the same time in the busiest stretch, not everyone who ever took part
    peak_total_headcount_required: int
    headcount_by_job: dict[str, int] = Field(default_factory=dict)
    quarry_and_dressing_workers: int
    stacking_workers: int
    support_and_guard_workers: int
    daily_human_food_mkcal: float
    daily_human_water_m3: float
    daily_animal_forage_tonnes: float
    daily_animal_water_m3: float
    annual_animal_forage_kt: float
    labor_regime: str
    shifts_per_day: int
    governing_upstream_bottleneck: str


class GateResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    gate_id: str
    name: str
    status: GateStatus
    min_margin: float  # >0 = safe headroom, <0 = violation magnitude
    governing_equation: str
    worst_elevation_m: float
    worst_course: int
    details: dict[str, float | str | int | bool] = Field(default_factory=dict)
    violations: list[str] = Field(default_factory=list)  # impossible: these fail the plan
    conditions: list[str] = Field(
        default_factory=list
    )  # limits without a decisive basis (core/conditions.py)

    @model_validator(mode="before")
    @classmethod
    def _file_conditions(cls, data: Any) -> Any:
        """Move soft messages to ``conditions``; a gate with only conditions is MARGINAL, not failed."""
        if not isinstance(data, dict) or not data.get("violations"):
            return data
        hard = [str(v) for v in data["violations"] if not isinstance(v, Condition)]
        conditions = [
            *data.get("conditions", []),
            *(str(v) for v in data["violations"] if isinstance(v, Condition)),
        ]
        status = data["status"]
        if not hard and status == GateStatus.HARD_FAIL:
            status = GateStatus.MARGINAL
        return {**data, "violations": hard, "conditions": conditions, "status": status}


class ConcordanceReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    category: ConcordanceCategory
    attested_matches: list[str] = Field(default_factory=list)
    novel_unattested: list[str] = Field(default_factory=list)
    t1_t2_tensions: list[str] = Field(default_factory=list)
    predicted_testable_traces: list[str] = Field(default_factory=list)


class FeasibilityReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    plan_id: str
    site_id: str
    supply_mode: Literal["infinite_base", "coupled"]
    input_hash: str
    overall_physics_verdict: Literal["PASS", "CONDITIONAL", "HARD_FAIL"]
    detailed_verdict: Literal["PASS", "CONDITIONAL", "BUDGET_EXCEEDED", "PHYSICALLY_BLOCKED"] = "PASS"
    overall_worldview_verdict: Literal["PASS", "WORLDVIEW_FAIL", "N/A"]
    gates: dict[str, GateResult]
    estimated_years_total: float
    estimated_years_bulk_stacking: float
    estimated_years_granite_campaign: float
    estimated_years_temp_works_and_finishing: float
    peak_deck_workers: int
    peak_total_stacking_workers: int
    total_temp_fill_m3: float
    embodied_mechanical_energy_tj: float
    gravity_floor_monument_tj: float
    bottleneck_summary: list[str]
    concordance: ConcordanceReport
    micro_des_audit: MicroDesAudit | None = None
    stochastic_summary: StochasticSummary | None = None
    engine2_report: Engine2Report | None = None
    subterranean_audit: SubterraneanAudit | None = None
    shadow_prices_years_per_plus10pct: dict[str, float] = Field(default_factory=dict)
    primitive_survival_fraction: float | None = None
    engine_constant_pass_rate: float | None = None

    @property
    def possible(self) -> bool:
        """Nothing impossible was found. The plan may still depend on conditions."""
        return self.overall_physics_verdict != "HARD_FAIL"

    @property
    def conditions(self) -> list[str]:
        return [c for g in self.gates.values() for c in g.conditions]

    def holds_like(self, base: FeasibilityReport) -> bool:
        """Still possible, and without a kind of condition that ``base`` does not have (numbers ignored)."""

        def kinds(rep: FeasibilityReport) -> set[str]:
            return {re.sub(r"\d[\d.,]*", "#", c) for c in rep.conditions}

        return self.possible and kinds(self) <= kinds(base)
