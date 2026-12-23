"""Turn Rosell Roig's inputs into plans for the frozen engine (docs/ai-workflow/sealed-test/translation.md).

    uv run python scripts/sealed_test_translate.py

Writes one plan per slope for the scored translation and for two others that are only reported.
"""

from __future__ import annotations

import json
import math
from typing import Any

import yaml

from pyramids.core.loaders import load_plan, repo_root

HERE = repo_root() / "docs" / "ai-workflow" / "sealed-test"
FACES = ["north", "east", "south", "west"]
# Our courses nearest to the heights where his number of roads changes
SIXTEEN, EIGHT, FOUR, TWO, ONE = (1, 6), (7, 15), (16, 187), (188, 204), (205, 210)


def _phase(name: str, courses: tuple[int, int], grade: float, **roads: Any) -> dict[str, Any]:
    return {
        "name": name,
        "course_start": courses[0],
        "course_end": courses[1],
        "edge_type": "integrated_edge_ramp",
        "grade_tan_theta": round(grade, 5),
        "corner_turn_pad_m": 4.5,
        "retaining_wall_type": "internal_masonry",
        "lubricant": "wetted_tafla_sleepers",
        "runaway_arrest": "bollard_chock_stations",
        "availability": 0.977,  # a stop every 6 h of 5 to 12 minutes
        **roads,
    }


def _roads(faces: int, tracks: int, up: int, down: int, lane_m: float) -> dict[str, Any]:
    return {
        "active_faces": FACES[:faces],
        "parallel_tracks_per_face": tracks,
        "lanes_up": up,
        "lanes_down": down,
        "lane_width_m": lane_m,
    }


def phases(kind: str, grade: float) -> list[dict[str, Any]]:
    """12 up and 4 down, 6 and 2, 3 and 1, then two and one road used both ways."""
    if kind == "scored":  # only the roads up, each 3.8 m wide and split in two narrow lanes
        low = [_roads(4, 3, 1, 1, 1.9), _roads(3, 2, 1, 1, 1.9), _roads(3, 1, 1, 1, 1.9)]
    elif kind == "all-roads-shared":  # every road, but up and down share each of them
        low = [_roads(4, 4, 1, 0, 3.8), _roads(4, 2, 1, 0, 3.8), _roads(4, 1, 1, 0, 3.8)]
    else:  # "wide-roads": only the roads up, each with two full lanes
        low = [_roads(4, 3, 1, 1, 3.8), _roads(3, 2, 1, 1, 3.8), _roads(3, 1, 1, 1, 3.8)]
    return [
        _phase("sixteen_roads", SIXTEEN, grade, **low[0]),
        _phase("eight_roads", EIGHT, grade, **low[1]),
        _phase("four_roads", FOUR, grade, **low[2]),
        _phase("two_roads", TWO, grade, **_roads(2, 1, 1, 0, 3.8)),
        _phase("one_road", ONE, grade, **_roads(1, 1, 1, 0, 3.8)),
    ]


def main() -> None:
    raw = json.loads((HERE / "inputs-raw.json").read_text())
    shared = raw["common_inputs_all_configurations"]
    base = yaml.safe_load((repo_root() / "plans/baselines/06b-rosell-roig-steelman.yaml").read_text())
    base["disputed_assumptions"] |= {
        "effective_shift_hours": float(shared["working_day"]["value"]),
        "working_days_per_year": round(365.25 * shared["working_week"]["value"] / 7),
    }
    for kind in ("scored", "all-roads-shared", "wide-roads"):
        folder = HERE / kind
        folder.mkdir(exist_ok=True)
        rows = []
        for item in raw["configurations"]:
            degrees = item["inputs"]["slope"]["value"]
            grade = math.tan(math.radians(degrees))
            plan = base | {
                "plan_id": f"sealed-{kind}-{item['name']}",
                "description": f"Rosell Roig's edge ramp at {degrees} degrees, translated ({kind}).",
                "lifting_phases": phases(kind, grade),
            }
            path = folder / f"{item['name']}.yaml"
            path.write_text(yaml.safe_dump(plan, sort_keys=False))
            load_plan(path)
            rows.append(
                {
                    "name": item["name"],
                    "plan": path.name,
                    "sledge": {
                        "mass_kg": shared["block_mass"]["value"],
                        "grade": round(grade, 5),
                        "mu_k": shared["friction_coefficient"]["value"],
                        "pull_n": shared["pull_per_worker_single_value"]["value"],
                    },
                }
            )
        inputs = {"his_time_covers": "unclear", "rock_core_m3": 0.0, "configurations": rows}
        (folder / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n")


if __name__ == "__main__":
    main()
