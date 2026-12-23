"""Loaders for SiteDossier, PrimitiveSet, WorldviewPreset, and ConstructionPlan."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

from pyramids.core.schemas import (
    ConstructionPlan,
    CourseSpec,
    PrimitiveSet,
    SiteDossier,
    WorldviewPreset,
)


def repo_root() -> Path:
    """Resolve repository root from package installation path."""
    return Path(__file__).resolve().parents[3]


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {path}")
    return data


def load_courses_csv(path: Path) -> list[CourseSpec]:
    courses: list[CourseSpec] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            kwargs: dict[str, Any] = {
                "course": int(row["course"]),
                "height_m": float(row["height_m"]),
                "z_bottom_m": float(row["z_bottom_m"]),
                "z_top_m": float(row["z_top_m"]),
                "side_length_m": float(row["side_length_m"]),
                "area_m2": float(row["area_m2"]),
                "gross_volume_m3": float(row["gross_volume_m3"]),
                "casing_volume_m3": float(row["casing_volume_m3"]),
                "core_volume_m3": float(row["core_volume_m3"]),
                "typical_block_mass_kg": float(row["typical_block_mass_kg"]),
            }
            if row.get("typical_block_length_m"):
                kwargs["typical_block_length_m"] = float(row["typical_block_length_m"])
            if row.get("typical_block_width_m"):
                kwargs["typical_block_width_m"] = float(row["typical_block_width_m"])
            if row.get("course_slope_deg"):
                kwargs["course_slope_deg"] = float(row["course_slope_deg"])
            courses.append(CourseSpec(**kwargs))
    return courses


def list_sites(base_dir: Path | None = None) -> list[str]:
    """Return sorted site IDs available under evidence/sites/."""
    root = base_dir or repo_root()
    sites_dir = root / "evidence" / "sites"
    if not sites_dir.exists():
        return []
    return sorted(p.name for p in sites_dir.iterdir() if p.is_dir() and (p / "site.yaml").exists())


def load_site(site_id: str = "giza-khufu", base_dir: Path | None = None) -> SiteDossier:
    root = base_dir or repo_root()
    site_dir = root / "evidence" / "sites" / site_id
    meta = load_yaml(site_dir / "site.yaml")
    courses = load_courses_csv(site_dir / "courses.csv")
    # Leave defaults out, so that a default block size is not mistaken for site data
    meta["courses"] = [c.model_dump(exclude_unset=True) for c in courses]
    return SiteDossier.model_validate(meta)


def load_primitives(base_dir: Path | None = None) -> PrimitiveSet:
    root = base_dir or repo_root()
    data = load_yaml(root / "evidence" / "primitives.yaml")
    data["engine"] = load_yaml(root / "evidence" / "engine-constants.yaml")
    return PrimitiveSet.model_validate(data)


def load_worldviews(base_dir: Path | None = None) -> dict[str, WorldviewPreset]:
    root = base_dir or repo_root()
    wv_dir = root / "worldviews"
    presets: dict[str, WorldviewPreset] = {}
    if not wv_dir.exists():
        return presets
    for path in sorted(wv_dir.glob("*.yaml")):
        wv = WorldviewPreset.model_validate(load_yaml(path))
        presets[wv.worldview_id] = wv
    return presets


def load_plan(path: Path) -> ConstructionPlan:
    return ConstructionPlan.model_validate(load_yaml(path))


def stable_input_hash(*models: Any) -> str:
    payload = [m.model_dump(mode="json") if hasattr(m, "model_dump") else m for m in models]
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()[:16]
