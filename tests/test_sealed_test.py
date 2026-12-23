"""The scripts for the sealed test, tried on invented numbers before any data are opened."""

from __future__ import annotations

import importlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest

from pyramids.core.loaders import repo_root

sys.path.insert(0, str(repo_root() / "scripts"))
sealed: Any = importlib.import_module("sealed_test")

CURVE = [[10.0, 1000.0], [20.0, 1800.0], [30.0, 2300.0]]


def _ours(times: list[float], covers: str = "stacking") -> dict[str, Any]:
    return {
        "his_time_covers": covers,
        "configurations": [
            {
                "name": f"c{i}",
                "band_rates": [400, 450, 170],
                "stacking_years": t,
                "with_filling_years": t + 3.0,
                "haulers": 25,
            }
            for i, t in enumerate(times)
        ],
        "cumulative_volume_m3": CURVE,
    }


def _his(times: list[float], **more: Any) -> dict[str, Any]:
    return {"configurations": [{"name": f"c{i}", "years": t, **more} for i, t in enumerate(times)]}


def _results(ours: dict[str, Any], his: dict[str, Any]) -> dict[str, str]:
    return {k: v["result"] for k, v in sealed.compare(ours, his).items()}


def test_missing_data_is_never_a_pass() -> None:
    assert set(_results(_ours([15.0]), {"configurations": []}).values()) == {"NOT_IN_DATASET"}


def test_agreement_passes_everything() -> None:
    times = [13.0, 15.0, 18.0, 20.0]
    his = _his(times, band_rates=[410, 460, 180], haulers=24) | {"cumulative_volume_m3": CURVE}
    assert set(_results(_ours(times), his).values()) == {"PASS"}


def test_speed_needs_the_order_and_the_ratio() -> None:
    assert _results(_ours([15.0]), _his([15.0], band_rates=[460, 410, 180]))["U1"] == "FAIL"
    flat = _results(_ours([15.0]), _his([15.0], band_rates=[400, 450, 390]))
    assert (flat["U1"], flat["U1b"]) == ("FAIL", "FAIL")


def test_one_plan_out_of_range_fails_the_time_test() -> None:
    assert _results(_ours([15.0, 15.0]), _his([15.0, 19.0]))["U2"] == "FAIL"


def test_a_fixed_guess_does_not_pass_the_added_tests() -> None:
    found = _results(_ours([16.5] * 4), _his([14.0, 16.0, 17.0, 19.0]))
    assert (found["U2"], found["U2b"], found["U2c"]) == ("PASS", "FAIL", "FAIL")


def test_an_unclear_time_must_pass_both_ways() -> None:
    assert _results(_ours([15.0]), _his([15.0]))["U2"] == "PASS"
    assert _results(_ours([15.0], "unclear"), _his([14.0]))["U2"] == "FAIL"  # 18 against 14
    assert _results(_ours([15.0], "unclear"), _his([16.0]))["U2"] == "PASS"


def test_two_plans_need_only_the_right_order() -> None:
    assert _results(_ours([14.0, 15.0]), _his([15.0, 18.0]))["U2c"] == "PASS"
    assert _results(_ours([15.0, 14.0]), _his([15.0, 18.0]))["U2c"] == "FAIL"


def test_volume_is_read_between_our_courses() -> None:
    his = _his([15.0]) | {"cumulative_volume_m3": [[15.0, 1400.0]]}
    assert sealed.compare(_ours([15.0]), his)["U4"]["detail"]["mean_error"] == 0.0


def test_a_rock_core_is_left_out_of_both() -> None:
    ours = _ours([15.0]) | {"rock_core_m3": 300.0}
    his = _his([15.0]) | {"cumulative_volume_m3": [[5.0, 1.0], [20.0, 1500.0]]}
    found = sealed.compare(ours, his)["U4"]
    assert found == {"result": "PASS", "detail": {"mean_error": 0.0, "points": 1}}


def test_a_plan_we_did_not_predict_stops_the_comparison() -> None:
    with pytest.raises(ValueError, match="no prediction"):
        sealed.compare(_ours([15.0]), _his([15.0, 16.0]))


def test_haulers_by_hand() -> None:
    """2,500 kg on the level at friction 0.2: 4,903 N, so 13 people of 400 N."""
    assert sealed.haulers(2500.0, 0.0, 0.2, 400.0) == 13


def test_the_prediction_repeats_the_published_numbers(tmp_path: Path) -> None:
    shutil.copy(repo_root() / "plans" / "baselines" / "06b-rosell-roig-steelman.yaml", tmp_path / "p.yaml")
    inputs = {"his_time_covers": "unclear", "configurations": [{"name": "06b", "plan": "p.yaml"}]}
    row = sealed.predict(json.loads(json.dumps(inputs)), tmp_path)["configurations"][0]
    assert row["band_rates"] == pytest.approx([409.1, 449.7, 169.3], abs=0.1)
    assert row["stacking_years"] == pytest.approx(14.45, abs=0.01)
    assert row["with_filling_years"] == pytest.approx(17.77, abs=0.01)
