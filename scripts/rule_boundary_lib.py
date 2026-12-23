"""Identify which gate rules a plan breaks. Shared by find_rule_boundaries.py and its test."""

from __future__ import annotations

import ast
import copy
import inspect
import re
from functools import cache
from pathlib import Path
from typing import Any, Literal, get_args, get_origin

import yaml
from pydantic import BaseModel, ValidationError

import pyramids.engine1 as engine1_pkg
import pyramids.engine2.subterranean as subterranean
import pyramids.engine2.supply as supply
from pyramids.core.invariants import InvariantError
from pyramids.core.loaders import load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, SimulatorConfig
from pyramids.engine1.gates import DELIVERY_PREFIX
from pyramids.engine1.simulator import evaluate_plan

ROOT = repo_root()
CONFIG_INPUTS = {
    "config.subterranean_volume_scale": 1.0,
    "config.subterranean_depth_override_m": 20.0,
    "config.primitive_corner": "central",
}


def plan_files() -> list[Path]:
    return sorted(
        [
            *ROOT.glob("plans/baselines/*.yaml"),
            *ROOT.glob("plans/wildcards/*.yaml"),
            *ROOT.glob("plans/agent-runs/*/plan.yaml"),
        ]
    )


def _template(node: ast.AST) -> str:
    """Message with every interpolated value replaced by {}."""
    if isinstance(node, ast.Call) and node.args:  # soft(message, hard_if=...)
        node = node.args[0]
    if isinstance(node, ast.Constant):
        return str(node.value)
    if isinstance(node, ast.JoinedStr):
        return "".join(str(v.value) if isinstance(v, ast.Constant) else "{}" for v in node.values)
    return "{}"


@cache
def _rules() -> list[tuple[str, re.Pattern[str]]]:
    files = sorted(Path(inspect.getfile(engine1_pkg)).parent.glob("g*.py"))
    files += [Path(inspect.getfile(supply)), Path(inspect.getfile(subterranean))]
    out: dict[str, re.Pattern[str]] = {}
    for f in files:
        for node in ast.walk(ast.parse(f.read_text())):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "append"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id.endswith("_violations")
            ):
                continue
            text = _template(node.args[0])
            gate = node.func.value.id.split("_")[0].upper()
            rx = ".*?".join(re.escape(part) for part in text.split("{}"))
            out[f"{gate}: {text}"] = re.compile(rf"^{gate}\|{rx}$", re.S)
    # Most specific first, so a message is matched to the template with the most literal text
    return sorted(out.items(), key=lambda kv: -len(kv[0].replace("{}", "")))


def all_rules() -> list[str]:
    return sorted(r for r, _ in _rules())


def full_plan(rel: str) -> dict[str, Any]:
    """Plan as a dict with every default written out, so each input can be varied."""
    data = ConstructionPlan.model_validate(yaml.safe_load((ROOT / rel).read_text())).model_dump(mode="json")
    return {**data, **CONFIG_INPUTS}


def scalar_paths(obj: Any, prefix: str = "") -> list[str]:
    if isinstance(obj, dict):
        items = [(k, v) for k, v in obj.items()]
    elif isinstance(obj, list):
        items = [(str(i), v) for i, v in enumerate(obj)]
    else:
        return [prefix]
    out: list[str] = []
    for k, v in items:
        out += scalar_paths(v, f"{prefix}/{k}" if prefix else k)
    return out


def get(obj: Any, path: str) -> Any:
    for key in path.split("/"):
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj


def _set(obj: Any, path: str, value: Any) -> None:
    *head, last = path.split("/")
    for key in head:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    if isinstance(obj, list):
        obj[int(last)] = value
    else:
        obj[last] = value


@cache
def enum_options(path: str) -> tuple[Any, ...]:
    if path == "config.primitive_corner":
        return ("low", "central", "high")
    typ: Any = ConstructionPlan
    for key in path.split("/"):
        if key.isdigit():
            typ = get_args(typ)[0]
        elif inspect.isclass(typ) and issubclass(typ, BaseModel) and key in typ.model_fields:
            typ = typ.model_fields[key].annotation
        else:
            return ()
    if typ is EdgeType:
        return tuple(e.value for e in EdgeType)
    return get_args(typ) if get_origin(typ) is Literal else ()


@cache
def _inputs(site_id: str) -> tuple[Any, Any]:
    return load_site(site_id), load_primitives()


def fired_rules(rel: str, changes: dict[str, Any], base: dict[str, Any] | None = None) -> set[str] | None:
    """Rules broken by a plan with some inputs replaced; None if the plan is not valid input."""
    data = copy.deepcopy(base if base is not None else full_plan(rel))
    for path, value in changes.items():
        _set(data, path, value)
    cfg = {k.split(".")[1]: data.pop(k) for k in CONFIG_INPUTS}
    try:
        plan = ConstructionPlan.model_validate(data)
        config = SimulatorConfig(supply_mode="coupled", include_subterranean_works=True, **cfg)
        site, prims = _inputs(plan.site_id)
        rep = evaluate_plan(site, prims, plan, config)
    except (
        InvariantError,
        ValidationError,
        ValueError,
        KeyError,
        IndexError,
        ZeroDivisionError,
        OverflowError,
    ):
        return None
    fired = set()
    for gate, res in rep.gates.items():
        for message in [*res.violations, *res.conditions]:
            v = message.removeprefix(DELIVERY_PREFIX)  # the same rules, applied to another stretch
            fired.add(next((name for name, rx in _rules() if rx.match(f"{gate}|{v}")), f"UNKNOWN {gate}|{v}"))
    return fired
