"""Every gate rule must fire just past its limit and stay quiet just inside it.

The plan pairs are in tests/data/rule_boundaries.json (scripts/find_rule_boundaries.py writes them).
"""

from __future__ import annotations

import importlib
import json
import sys
from typing import Any

import pytest

from pyramids.core.loaders import repo_root

sys.path.insert(0, str(repo_root() / "scripts"))
lib: Any = importlib.import_module("rule_boundary_lib")
DATA: dict[str, Any] = json.loads((repo_root() / "tests/data/rule_boundaries.json").read_text())


@pytest.mark.parametrize("row", DATA["boundaries"], ids=lambda r: r["rule"][:60])
def test_rule_fires_only_past_its_limit(row: dict[str, Any]) -> None:
    inside = lib.fired_rules(row["plan"], {row["input"]: row["passes"]})
    past = lib.fired_rules(row["plan"], {row["input"]: row["fails"]})
    assert inside is not None and past is not None
    assert row["rule"] not in inside, f"fires at {row['input']}={row['passes']}, inside its limit"
    assert row["rule"] in past, f"does not fire at {row['input']}={row['fails']}, past its limit"


def test_every_rule_is_tested_or_listed_as_uncovered() -> None:
    covered = {r["rule"] for r in DATA["boundaries"]}
    assert covered | set(DATA["uncovered"]) == set(lib.all_rules())
