"""Behaviour fixed after the 2026-12-22 review."""

from __future__ import annotations

import importlib
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from pyramids.bounds.closed_form import compute_face_wedge_sliding
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_yaml, repo_root
from pyramids.core.schemas import ConstructionPlan, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.ramp_kinematics import _ramp_channels, _ramp_headway_parts_s
from pyramids.micro_des.spot_checker import run_micro_des_audit

ROOT = repo_root()
HOUDIN = ROOT / "plans/baselines/04b-houdin-steelman-2shift.yaml"
ROSELL = ROOT / "plans/baselines/06b-rosell-roig-steelman.yaml"
W1A = ROOT / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml"
COUPLED = SimulatorConfig(supply_mode="coupled")


def _with_phase(plan: ConstructionPlan, index: int, **changes: Any) -> ConstructionPlan:
    phases = list(plan.lifting_phases)
    phases[index] = phases[index].model_copy(update=changes)
    return plan.model_copy(update={"lifting_phases": phases})


def test_one_helix_is_one_channel_however_many_faces_it_wraps() -> None:
    houdin, rosell, w1a = load_plan(HOUDIN), load_plan(ROSELL), load_plan(W1A)
    assert _ramp_channels(houdin.lifting_phases[1]) == 1
    assert _ramp_channels(w1a.lifting_phases[1]) == 1
    assert _ramp_channels(rosell.lifting_phases[0]) == 4
    site, prims = load_site("giza-khufu"), load_primitives()
    one = evaluate_plan(site, prims, houdin, COUPLED)
    four = evaluate_plan(site, prims, _with_phase(houdin, 1, parallel_tracks_per_face=4), COUPLED)
    assert {k for k, g in one.gates.items() if g.violations} == {"G2", "G6", "G7"}
    assert one.estimated_years_bulk_stacking > 2.0 * four.estimated_years_bulk_stacking


def test_open_edge_channels_need_their_back_wall_height() -> None:
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(ROSELL)
    phase = plan.lifting_phases[0]
    # Four roads: the next one above has climbed one side, between two level pads (v4.26)
    pad = max((phase.lanes_up + phase.lanes_down) * phase.lane_width_m, phase.corner_turn_pad_m)
    tan, grade = math.tan(math.radians(site.slope_deg)), phase.grade_tan_theta
    side_min = pad * tan * (1.0 + grade / tan) / grade + 2.0 * pad
    ok_course = max(c.course for c in site.courses if c.side_length_m > side_min)
    for course_end, overlaps in ((ok_course, False), (ok_course + 1, True)):
        lower = phase.model_copy(update={"course_end": course_end})
        top = phase.model_copy(
            update={"name": "top", "course_start": course_end + 1, "active_faces": ["south"]}
        )
        rep = evaluate_plan(site, prims, plan.model_copy(update={"lifting_phases": [lower, top]}), COUPLED)
        hits = [v for v in rep.gates["G2"].violations if "channels overlap" in v and phase.name in v]
        assert bool(hits) is overlaps


def test_ramp_on_the_face_slides_unless_seating_is_declared() -> None:
    tan_face = 1.273
    fos, needed = compute_face_wedge_sliding(15.0, tan_face, 0.6, 0.0, 2200.0, 9.81, 1.2)
    assert fos == pytest.approx(0.6 / tan_face)
    assert compute_face_wedge_sliding(15.0, tan_face, 0.6, needed, 2200.0, 9.81, 1.2)[0] == pytest.approx(1.2)
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(W1A)
    assert evaluate_plan(site, prims, plan, COUPLED).detailed_verdict == "PHYSICALLY_BLOCKED"
    for i in (1, 2):
        plan = _with_phase(
            plan, i, face_interface_cohesion_pa=9.0e4, face_interface_mechanism="keyed headers"
        )
    assert not evaluate_plan(site, prims, plan, COUPLED).gates["G3"].violations


def test_declared_seating_needs_a_mechanism() -> None:
    data = load_yaml(W1A)
    data["lifting_phases"][1]["face_interface_cohesion_pa"] = 5.0e4
    with pytest.raises(ValidationError, match="face_interface_mechanism"):
        ConstructionPlan.model_validate(data)


def test_corner_time_overlaps_the_safety_buffer() -> None:
    prims, plan = load_primitives(), load_plan(ROSELL)
    ec = prims.engine
    straight, corner = _ramp_headway_parts_s(
        prims, plan, plan.lifting_phases[0], load_site().courses[60], 0.2, "central"
    )
    turn = ec.ramp_turn_90_dwell_s.central
    assert turn < corner < straight + turn


def test_course_one_is_not_hauled_up_the_ramp() -> None:
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(ROSELL)
    heavier = site.courses[0].model_copy(update={"typical_block_mass_kg": 9000.0})
    changed = site.model_copy(update={"courses": [heavier, *site.courses[1:]]})
    base = evaluate_plan(site, prims, plan, COUPLED).gates["G5"].min_margin
    assert evaluate_plan(changed, prims, plan, COUPLED).gates["G5"].min_margin == base


def test_misspelled_inputs_are_rejected() -> None:
    for where in ("lifting_phases", "disputed_assumptions", "megalith_plan"):
        data = load_yaml(W1A)
        target = data[where][0] if where == "lifting_phases" else data[where]
        target["lanes_upp"] = 3
        with pytest.raises(ValidationError, match="lanes_upp"):
            ConstructionPlan.model_validate(data)


def test_eval_checks_supply_by_default_and_reports_bad_files() -> None:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, "-m", "pyramids.cli", "eval", *args]
        return subprocess.run(cmd, capture_output=True, text=True)

    assert "G7 [" in run(str(HOUDIN)).stdout
    partial = run(str(HOUDIN), "--no-supply").stdout
    assert "PARTIAL" in partial and "G7 [" not in partial
    missing = run("no-such-plan.yaml")
    assert missing.returncode != 0 and "Traceback" not in missing.stderr


def test_thick_ropes_are_labelled_not_blocked() -> None:
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(W1A)
    limit = prims.rope_thickest_find_m.central
    for d, labelled in ((limit, False), (limit + 0.005, True)):
        mp = plan.megalith_plan.model_copy(update={"rope_diameter_m": d})
        rep = evaluate_plan(site, prims, plan.model_copy(update={"megalith_plan": mp}), COUPLED)
        assert any(n.startswith("Rope ") for n in rep.concordance.novel_unattested) is labelled
        assert not rep.gates["G4"].violations


def test_rule_dating_survives_a_line_inserted_above(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    audit: Any = importlib.import_module("rule_ablation_audit")

    def git(*args: str) -> str:
        ident = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        cmd = ["git", "-C", str(tmp_path), *ident, *args]
        return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout

    git("init", "-q")
    src = tmp_path / "rules.py"
    src.write_text("first\nsecond\n")
    git("add", "rules.py")
    git("commit", "-qm", "v1 first")
    src.write_text("first\nsecond changed\n")
    git("commit", "-qam", "v2 second")
    src.write_text("inserted\nfirst\nsecond changed\n")
    monkeypatch.setattr(audit, "ROOT", tmp_path)
    assert audit._blame("rules.py", 2, "HEAD")["version"] == "v1"
    assert audit._blame("rules.py", 3, "HEAD")["version"] == "v2"
    assert audit._blame("rules.py", 1, "HEAD")["version"] == "uncommitted"


def _scaled(prims: Any, field: str, factor: float) -> Any:
    old = getattr(prims, field)
    new = old.model_copy(update={k: getattr(old, k) * factor for k in ("low", "central", "high")})
    return prims.model_copy(update={field: new})


def test_toe_bearing_and_copper_rules_fire_only_past_their_limits() -> None:
    """Rules no archived plan can reach by changing its own inputs, reached through the primitives."""
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(W1A)
    for field, gate, text, ok, bad in (
        ("limestone_bearing_mpa", "G3", "eccentric ramp toe bearing", 1.0, 0.05),
        ("copper_loss_g_per_cm3_granite", "G7", "copper wear", 1.0, 20.0),
    ):
        for factor, fires in ((ok, False), (bad, True)):
            rep = evaluate_plan(site, _scaled(prims, field, factor), plan, COUPLED)
            assert (
                any(text in v for v in [*rep.gates[gate].violations, *rep.gates[gate].conditions]) is fires
            ), (field, factor)


def test_runner_contact_rule_fires_at_its_limit() -> None:
    site, prims, plan = load_site("giza-khufu"), load_primitives(), load_plan(W1A)
    meg = site.megaliths[0]
    runners = max(2, math.ceil(meg.width_m))
    limit_kg = 1.5e6 / 1.2 * runners * meg.length_m * 0.25 / (3.0 * prims.gravity_m_s2.central)
    for factor, fires in ((0.98, False), (1.02, True)):
        heavy = meg.model_copy(update={"unit_mass_central_kg": limit_kg * factor})
        rep = evaluate_plan(
            site.model_copy(update={"megaliths": [heavy, *site.megaliths[1:]]}), prims, plan, COUPLED
        )
        assert any("runner contact stress" in v for v in rep.gates["G3"].conditions) is fires


def test_micro_des_day_length_follows_the_engine_constants() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()

    def placed(plan: ConstructionPlan, **scale: float) -> int:
        ec = prims.engine
        fields = {
            k: getattr(ec, k).model_copy(update={"central": getattr(ec, k).central * f})
            for k, f in scale.items()
        }
        changed = prims.model_copy(update={"engine": ec.model_copy(update=fields)})
        audit = run_micro_des_audit(site, changed, plan, courses=[60])
        return audit.course_details[0].blocks_placed_2d

    for plan, field in (
        (load_plan(W1A), "shift_productive_frac_1shift"),
        (load_plan(HOUDIN), "shift_productive_frac_2shift"),
        (load_plan(HOUDIN), "two_shift_daily_multiplier"),
    ):
        assert placed(plan, **{field: 0.5}) < 0.7 * placed(plan), field


def test_schema_example_in_the_docs_loads(tmp_path: Path) -> None:
    text = (repo_root() / "docs/plan-schema-and-agent-protocol.md").read_text(encoding="utf-8")
    example = text.split("```yaml\n", 1)[1].split("```", 1)[0]
    path = tmp_path / "plan.yaml"
    path.write_text(example, encoding="utf-8")
    assert load_plan(path).lifting_phases
