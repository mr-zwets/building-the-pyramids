"""Rule-ablation audit: which individual engine rules decide each HARD_FAIL, and when were they added?

Complements ``constant_sensitivity_audit.py``, which perturbs numeric thresholds but cannot ask
whether a rule should exist at all. Here every ``*_violations.append(...)`` call site in the audited
modules is a *rule*. Gate status in Simulator v3.x is ``HARD_FAIL`` iff its violation list is
non-empty, so disabling one call site removes exactly that rule.

For each baseline-HARD_FAIL plan the audit:

1. records every rule site that fires (instrumented run);
2. disables all fired rules (repeating while newly exposed rules fire) to check the plan can pass at
   all with rules removed;
3. shrinks that set to a 1-minimal *rescue set*: re-enabling any single rule in it makes the plan
   fail again.

Each rule is labelled with the commit that last changed its ``if`` condition (``git blame``), the
gate it feeds, whether a citation appears within 3 lines, and a coarse kind:

- ``budget``: a G6 / G7 rule (duration, headcount, fuel, timber, copper, quarry capacity vs. a limit);
- ``categorical``: a G1-G5 rule (geometry, stability, rigging, traction, tech tier).

This is the same split FeasibilityReport.detailed_verdict uses (BUDGET_EXCEEDED vs PHYSICALLY_BLOCKED).

Plans are grouped by the evaluator's own concordance category (ATTESTED / NOVEL_COMPATIBLE /
TENSIONED / ANACHRONISTIC), so "conventional vs. unconventional" is not chosen by hand.

The source files on disk are never modified. Reproduce:
    uv run python scripts/rule_ablation_audit.py
"""

from __future__ import annotations

import argparse
import ast
import builtins
import glob
import json
import re
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path
from typing import Any

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

sys.path.insert(0, str(Path(__file__).resolve().parent))
import constant_sensitivity_audit as csa  # noqa: E402

ROOT = repo_root()
MODULES = csa.DEFAULT_MODULES

# Engine 1 was a single gates.py up to this commit; the split into per-gate modules moved rules without
# changing them. Rules that exist there are dated from that file, so the split does not re-date them.
PRE_SPLIT_REV = "f0c8707"
PRE_SPLIT_PATH = "src/pyramids/engine1/gates.py"

_FIRED: set[int] = set()
setattr(builtins, "_RULE_FIRED", _FIRED)  # noqa: B010 - instrumented engine source looks this name up


def _rule_sites(mod: str, src: bytes) -> list[dict[str, Any]]:
    tree = ast.parse(src)
    parents: dict[int, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[id(child)] = node
    lines = src.decode().splitlines()
    sites = []
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "append"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id.endswith("_violations")
        ):
            continue
        assert node.end_lineno is not None and node.end_col_offset is not None
        cond_line, cond_src, p = node.lineno, "", parents.get(id(node))
        while p is not None and not isinstance(p, (ast.FunctionDef, ast.Module)):
            if isinstance(p, (ast.If, ast.For, ast.While)):
                cond_line = p.lineno
                cond_src = (
                    ast.get_source_segment(
                        src.decode(), p.test if isinstance(p, ast.If | ast.While) else p.iter
                    )
                    or ""
                )
                break
            p = parents.get(id(p))
        msg = ast.get_source_segment(src.decode(), node) or ""
        ctx = "\n".join(lines[max(0, cond_line - 4) : node.end_lineno])
        sites.append(
            {
                "module": mod,
                "list": node.func.value.id,
                "line": node.lineno,
                "col": node.col_offset,
                "end_line": node.end_lineno,
                "end_col": node.end_col_offset,
                "cond_line": cond_line,
                "condition": " ".join(cond_src.split())[:160],
                "message": " ".join(msg.split())[:220],
                "cited_nearby": bool(csa.CITATION_RE.search(ctx)),
                # Same split as FeasibilityReport.detailed_verdict (v4.0 commit B): G6/G7 limits are
                # budgets, G1-G5 are physical/categorical.
                "kind": "budget"
                if node.func.value.id in ("g6_violations", "g7_violations")
                else "categorical",
            }
        )
    sites.sort(key=lambda s: (s["line"], s["col"]))
    return sites


def _variant(src: bytes, sites: list[tuple[int, dict[str, Any]]], disabled: set[int]) -> bytes:
    lines = src.split(b"\n")
    for rid, s in sorted(sites, key=lambda t: (t[1]["line"], t[1]["col"]), reverse=True):
        l0, l1 = s["line"] - 1, s["end_line"] - 1
        head, tail = lines[l0][: s["col"]], lines[l1][s["end_col"] :]
        if rid in disabled:
            body = b"None"
        else:
            orig = b"\n".join([lines[l0][s["col"] :]] + lines[l0 + 1 : l1] + [lines[l1][: s["end_col"]]])
            if l0 == l1:
                orig = lines[l0][s["col"] : s["end_col"]]
            body = b"(" + orig + b", _RULE_FIRED.add(" + str(rid).encode() + b"))"
        new = (head + body + tail).split(b"\n")
        lines[l0 : l1 + 1] = new
    return b"\n".join(lines)


class Engine:
    def __init__(self, sites: list[dict[str, Any]]) -> None:
        self.sites = sites
        self._cache: dict[frozenset[int], list[tuple[types.ModuleType, str, Any]]] = {}

    def run(self, site: Any, prims: Any, plan: Any, disabled: set[int]) -> tuple[Any, set[int]]:
        undo: list[tuple[types.ModuleType, str, Any]] = []
        try:
            for mod in MODULES:
                own = [(i, s) for i, s in enumerate(self.sites) if s["module"] == mod]
                undo += csa._swap_in(mod, _variant(csa._SOURCES[mod], own, disabled))
            _FIRED.clear()
            try:
                rep = evaluate_plan(site, prims, plan, SimulatorConfig(supply_mode="coupled"))
            except Exception as exc:  # noqa: BLE001 - removing a rule can break a downstream invariant
                return exc, set(_FIRED)
            return rep, set(_FIRED)
        finally:
            for m, attr, val in reversed(undo):
                setattr(m, attr, val)


def _fails(rep: Any) -> bool:
    return isinstance(rep, Exception) or "HARD_FAIL" in str(rep.overall_physics_verdict)


def _blame(path: str, line: int, rev: str) -> dict[str, str]:
    # Rule line numbers come from the working tree, so blame the working-tree text, not the file at rev
    cmd = ["git", "-C", str(ROOT), "blame", "--porcelain", "--contents", str(ROOT / path)]
    if path == PRE_SPLIT_PATH:  # pre-split line numbers refer to the file at rev itself
        cmd = cmd[:-2]
    out = subprocess.run(
        [*cmd, "-L", f"{line},{line}", rev, "--", path], capture_output=True, text=True, check=True
    ).stdout
    sha = out.split()[0][:7]
    if set(sha) == {"0"}:
        return {"commit": "uncommitted", "version": "uncommitted", "summary": ""}
    summary = next((ln[8:] for ln in out.splitlines() if ln.startswith("summary ")), "")
    m = re.search(r"v\d+(\.\d+)?", summary)
    label = (
        m.group(0)
        if m
        else ("v1" if re.match(r"Phase [0-3]|Evidence|init|Document", summary) else summary[:24])
    )
    return {"commit": sha, "version": label, "summary": summary[:90]}


def _original_line_text(path: str, line: int, rev: str) -> str:
    """Text of `line` as last written by a commit not listed in .git-blame-ignore-revs.

    Behaviour-neutral refactors (e.g. v4.0 commit A, which moved literals into
    evidence/engine-constants.yaml) rewrite rule conditions; tracing past them keeps rule dating stable.
    """
    cmd = ["git", "-C", str(ROOT), "blame", "--porcelain", "-L", f"{line},{line}"]
    if path != PRE_SPLIT_PATH:
        cmd += ["--contents", str(ROOT / path)]
    if (ROOT / ".git-blame-ignore-revs").exists():
        cmd += ["--ignore-revs-file", str(ROOT / ".git-blame-ignore-revs")]
    out = subprocess.run([*cmd, rev, "--", path], capture_output=True, text=True, check=True).stdout
    head = out.split("\n", 1)[0].split()
    sha, orig_line = head[0], int(head[1])
    if set(sha) == {"0"}:
        return (ROOT / path).read_text().splitlines()[line - 1].strip()
    orig_path = next((ln[9:] for ln in out.splitlines() if ln.startswith("filename ")), path)
    src = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{sha}:{orig_path}"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    return src[orig_line - 1].strip()


def _introduced(paths: list[str], needle: str, rev: str) -> dict[str, str] | None:
    out = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--reverse", "--format=%h%x09%s", "-S", needle, rev, "--", *paths],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    if not out:
        return None
    sha, summary = out[0].split("\t", 1)
    m = re.search(r"v\d+(\.\d+)?", summary)
    label = (
        m.group(0)
        if m
        else ("v1" if re.match(r"Phase [0-3]|Evidence|init|Document", summary) else summary[:24])
    )
    return {"commit": sha, "version": label, "summary": summary[:90]}


def _legacy_condition_lines() -> dict[str, list[int]]:
    """Condition line numbers in the pre-split gates.py, keyed by condition text and message."""
    src = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{PRE_SPLIT_REV}:{PRE_SPLIT_PATH}"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    lines = src.splitlines()
    out: dict[str, list[int]] = {}
    for s in _rule_sites("legacy", src.encode()):
        out.setdefault(f"{lines[s['cond_line'] - 1].strip()}|{s['message']}", []).append(s["cond_line"])
    return out


def _tracked(path: str, rev: str) -> bool:
    cmd = ["git", "-C", str(ROOT), "cat-file", "-e", f"{rev}:{path}"]
    return subprocess.run(cmd, capture_output=True).returncode == 0


ENABLER_FIELDS = (
    "edge_type",
    "drive_mode",
    "ballast_mode",
    "contact_type",
    "energy_reset_mode",
    "lubricant",
    "haul_unit",
    "rope_redirection",
    "runaway_arrest",
    "stone_form",
)
EDGE_KEYS = ("edge_type", "final_lift_mechanism", "delivery_mechanism")


def _schema_options(schema_src: str) -> list[tuple[str, str]]:
    """(field, option) for every Literal option of ENABLER_FIELDS plus every EdgeType value."""
    tree = ast.parse(schema_src)
    opts: set[tuple[str, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "EdgeType":
            for st in node.body:
                if isinstance(st, ast.Assign) and isinstance(st.value, ast.Constant):
                    opts.add(("edge_type", str(st.value.value)))
        if (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id in ENABLER_FIELDS
        ):
            for c in ast.walk(node.annotation):
                if isinstance(c, ast.Constant) and isinstance(c.value, str):
                    opts.add((node.target.id, c.value))
    return sorted(opts)


def _plan_uses(obj: Any, field: str, option: str) -> bool:
    keys = EDGE_KEYS if field == "edge_type" else (field,)
    if isinstance(obj, dict):
        return any((k in keys and v == option) or _plan_uses(v, field, option) for k, v in obj.items())
    if isinstance(obj, list):
        return any(_plan_uses(v, field, option) for v in obj)
    return False


def _enabler_ledger(rev: str, prims: Any) -> list[dict[str, Any]]:
    """Plan options (mechanisms, materials, exemptions) with their introducing commit and the verdicts
    of every plan, at any site, that uses them. Mirrors the rule table: rules can only fail plans,
    options are how plans pass."""
    import yaml

    schema_path = "src/pyramids/core/schemas.py"
    options = _schema_options((ROOT / schema_path).read_text())
    plan_files = sorted(glob.glob(str(ROOT / "plans/**/*.yaml"), recursive=True))
    raw = {p: yaml.safe_load(Path(p).read_text()) for p in plan_files}
    verdicts: dict[str, str] = {}
    for p in plan_files:
        plan = load_plan(Path(p))
        rep = evaluate_plan(load_site(plan.site_id), prims, plan, SimulatorConfig(supply_mode="coupled"))
        verdicts[p] = str(rep.detailed_verdict)
    ledger = []
    for field, option in options:
        intro = _introduced([schema_path], f'"{option}"', rev) or {
            "commit": "?",
            "version": "?",
            "summary": "",
        }
        users = [p for p in plan_files if _plan_uses(raw[p], field, option)]
        ledger.append(
            {
                "field": field,
                "option": option,
                "version": intro["version"],
                "commit": intro["commit"],
                "plans": {str(Path(p).relative_to(ROOT)): verdicts[p] for p in users},
            }
        )
    return ledger


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", default="giza-khufu")
    ap.add_argument("--rev", default="HEAD")
    ap.add_argument("--out", default="reports/rule-ablation-audit")
    args = ap.parse_args()

    prims = load_primitives()
    sites: list[dict[str, Any]] = []
    for mod in MODULES:
        __import__(mod)
        path = sys.modules[mod].__file__
        assert path is not None
        csa._FILES[mod] = path
        csa._SOURCES[mod] = Path(path).read_bytes()
        sites += _rule_sites(mod, csa._SOURCES[mod])
    files = [str(Path(csa._FILES[m]).relative_to(ROOT)) for m in MODULES]
    if PRE_SPLIT_PATH not in files:
        files.append(PRE_SPLIT_PATH)
    legacy = _legacy_condition_lines()
    seen: Counter[str] = Counter()
    for s in sites:
        rel = str(Path(csa._FILES[s["module"]]).relative_to(ROOT))
        s["file"] = rel
        if ".engine1." in s["module"]:
            text = csa._SOURCES[s["module"]].decode().splitlines()[s["cond_line"] - 1].strip()
            key = f"{text}|{s['message']}"
            hits = legacy.get(key, [])
            if seen[key] < len(hits):
                line = hits[seen[key]]
                seen[key] += 1
                s["last_changed"] = _blame(PRE_SPLIT_PATH, line, PRE_SPLIT_REV)
                cond_text = _original_line_text(PRE_SPLIT_PATH, line, PRE_SPLIT_REV)
                s.update(_introduced([PRE_SPLIT_PATH], cond_text, PRE_SPLIT_REV) or s["last_changed"])
                continue
        if not _tracked(rel, args.rev):
            s["last_changed"] = {"commit": "uncommitted", "version": "uncommitted", "summary": ""}
            s.update(s["last_changed"])
            continue
        s["last_changed"] = _blame(rel, s["cond_line"], args.rev)
        # Condition line as written before any ignored (behaviour-neutral) refactor commit.
        cond_text = _original_line_text(rel, s["cond_line"], args.rev)
        # First commit in which this exact condition line appears (falls back to blame).
        s.update(_introduced(files, cond_text, args.rev) or s["last_changed"])
    eng = Engine(sites)

    paths = sorted(
        glob.glob(str(ROOT / "plans/baselines/*.yaml"))
        + glob.glob(str(ROOT / "plans/wildcards/*.yaml"))
        + glob.glob(str(ROOT / "plans/agent-runs/*/plan.yaml"))
    )
    plans = []
    for p in paths:
        plan = load_plan(Path(p))
        if plan.site_id == args.site:
            plans.append((str(Path(p).relative_to(ROOT)), load_site(plan.site_id), plan))

    budget_ids = {i for i, s in enumerate(sites) if s["kind"] == "budget"}

    def minimal(site: Any, plan: Any, removable: set[int], always_off: set[int]) -> set[int] | None:
        """1-minimal subset of rules (drawn from fired rules not in always_off) whose removal lets plan pass."""
        disabled = set(always_off)
        rep: Any = None
        for _ in range(10):  # expose rules hidden behind the first ones
            rep, fired = eng.run(site, prims, plan, disabled)
            new = (fired & removable) - disabled
            if not _fails(rep) or not new:
                break
            disabled |= new
        if _fails(rep):
            return None
        cand = disabled - always_off
        for r in sorted(cand):
            trial = (cand - {r}) | always_off
            rep3, _ = eng.run(site, prims, plan, trial)
            if not _fails(rep3):
                cand = cand - {r}
        return cand

    all_ids = set(range(len(sites)))
    cat_ids = all_ids - budget_ids
    results: dict[str, Any] = {}
    fire_counter: Counter[int] = Counter()
    for pid, site, plan in plans:
        rep, fired = eng.run(site, prims, plan, set())
        conc = rep.concordance.category.value if not isinstance(rep, Exception) else "?"
        entry: dict[str, Any] = {
            "baseline_fail": _fails(rep),
            "concordance": conc,
            "years": None if isinstance(rep, Exception) else rep.estimated_years_total,
            "fired": sorted(fired),
            "fired_budget": sorted(fired & budget_ids),
        }
        for r in fired:
            fire_counter[r] += 1
        if _fails(rep):
            rs = minimal(site, plan, all_ids, set())
            entry["rescue_set"] = sorted(rs) if rs is not None else None
            # Categorical blockers with every budget (duration, workforce, fuel, timber, copper) lifted.
            cs = minimal(site, plan, cat_ids, budget_ids)
            entry["categorical_rescue_set"] = sorted(cs) if cs is not None else None
            entry["fails_on_budgets_only"] = cs == set()
        results[pid] = entry
        print(
            f"{pid}: fail={entry['baseline_fail']} fired={len(fired)} cat={entry.get('categorical_rescue_set')}"
        )

    # Version counterfactual: switch off all categorical rules first introduced in one version.
    versions = sorted({sites[i]["version"] for i in cat_ids})
    counterfactual: dict[str, Any] = {}
    for ver in versions:
        off = {i for i in cat_ids if sites[i]["version"] == ver}
        flips_b, flips_nb = [], []
        for pid, site, plan in plans:
            if not results[pid]["baseline_fail"]:
                continue
            rep_b, _ = eng.run(site, prims, plan, off)
            rep_nb, _ = eng.run(site, prims, plan, off | budget_ids)
            if not _fails(rep_b):
                flips_b.append(pid)
            if not _fails(rep_nb):
                flips_nb.append(pid)
        counterfactual[ver] = {
            "n_categorical_rules": len(off),
            "rescued_with_budgets": flips_b,
            "rescued_if_budgets_lifted": flips_nb,
        }

    ledger = _enabler_ledger(args.rev, prims)
    rev = csa._git_rev()
    out = ROOT / args.out
    out.with_suffix(".json").write_text(
        json.dumps(
            {
                "site": args.site,
                "source": rev,
                "rules": sites,
                "plans": results,
                "version_counterfactual": counterfactual,
                "enabler_ledger": ledger,
            },
            indent=1,
        )
    )
    _markdown(out.with_suffix(".md"), args, rev, sites, results, fire_counter, counterfactual, ledger)
    print(f"wrote {out.with_suffix('.json')} and {out.with_suffix('.md')}")


def _name(pid: str) -> str:
    return Path(pid).parent.name if "agent-runs" in pid else Path(pid).stem


def _markdown(
    path: Path,
    args: argparse.Namespace,
    rev: str,
    sites: list[dict[str, Any]],
    results: dict[str, Any],
    fire_counter: Counter[int],
    counterfactual: dict[str, Any],
    ledger: list[dict[str, Any]],
) -> None:
    n_budget = sum(1 for s in sites if s["kind"] == "budget")

    def rl(ids: list[int] | None) -> str:
        if ids is None:
            return "not rescuable"
        return ", ".join(f"R{r}" for r in ids) if ids else "none"

    L = [
        f"# Rule-Ablation Audit ({args.site})",
        "",
        f"Generated by `uv run python scripts/rule_ablation_audit.py`. Simulator source: `{rev}`. "
        "Coupled supply, no Micro-DES, no shocks, G8 off. A *rule* is one `*_violations.append(...)` call "
        "site in the Engine 1 gate modules / `supply.py`. A *rescue set* is a 1-minimal set of rules whose removal lets a "
        "plan pass (re-enabling any one of them makes it fail again). *Budget* rules are the G6/G7 rules "
        "(the BUDGET_EXCEEDED side of `detailed_verdict`); all others are *categorical*. "
        "*Introduced* is the first commit containing the rule's exact condition line (`git log -S`). "
        "Version labels are approximate.",
        "",
        f"- Rule sites: **{len(sites)}** ({len(sites) - n_budget} categorical, {n_budget} budget)",
        f"- Rule sites with a citation within 3 lines: **{sum(1 for s in sites if s['cited_nearby'])}**",
        f"- Rule sites that fire on at least one {args.site} plan: **{len(fire_counter)}**",
        "",
        "## Baseline-HARD_FAIL plans",
        "",
        "| Plan | Concordance | Years | Rescue set (all rules) | Categorical blockers (budgets lifted) | Budget rules fired |",
        "|---|---|---:|---|---|---|",
    ]
    fails = [(p, e) for p, e in results.items() if e["baseline_fail"]]
    for pid, e in sorted(fails, key=lambda kv: (len(kv[1]["categorical_rescue_set"] or [99]), kv[0])):
        L.append(
            f"| `{_name(pid)}` | {e['concordance']} | {e['years']} | {rl(e['rescue_set'])} | "
            f"{rl(e['categorical_rescue_set'])} | {rl(e['fired_budget'])} |"
        )
    used = sorted(
        {r for _, e in fails for r in (e["rescue_set"] or []) + (e["categorical_rescue_set"] or [])}
    )
    L += [
        "",
        "## Rules that decide at least one verdict",
        "",
        "| Rule | Gate | Kind | Cited? | Introduced | Location | Decisive for | Condition |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in used:
        s = sites[r]
        plans_for = [
            _name(p)
            for p, e in fails
            if r in (e["rescue_set"] or []) or r in (e["categorical_rescue_set"] or [])
        ]
        cond = s["condition"].replace("|", "\\|")
        L.append(
            f"| R{r} | `{s['list'].split('_')[0].upper()}` | {s['kind']} | {'yes' if s['cited_nearby'] else '**no**'} | "
            f"{s['version']} (`{s['commit']}`) | `{s['file'].split('/')[-1]}:{s['cond_line']}` | "
            f"{', '.join(plans_for)} | `{cond}` |"
        )
    cats = sorted({e["concordance"] for _, e in fails})
    by_ver: dict[str, Counter[str]] = {}
    for _, e in fails:
        for r in e["categorical_rescue_set"] or []:
            by_ver.setdefault(sites[r]["version"], Counter())[e["concordance"]] += 1
    L += [
        "",
        "## Categorical blockers by version introduced vs. plan concordance",
        "",
        "Counts of (rule, plan) pairs where a categorical rule is in the plan's categorical blocker set.",
        "",
        "| Introduced | " + " | ".join(cats) + " |",
        "|---|" + "---:|" * len(cats),
    ]
    for ver, cnt in sorted(by_ver.items()):
        L.append(f"| {ver} | " + " | ".join(str(cnt.get(c, 0)) for c in cats) + " |")
    L += [
        "",
        "## Version counterfactual",
        "",
        "All categorical rules first introduced in one version are switched off together; everything else "
        "is unchanged. Lists baseline-HARD_FAIL plans that then pass.",
        "",
        "| Introduced | Categorical rules | Plans rescued (budgets kept) | Plans rescued (budgets also lifted) |",
        "|---|---:|---|---|",
    ]
    for ver, cf in counterfactual.items():
        L.append(
            f"| {ver} | {cf['n_categorical_rules']} | "
            f"{', '.join(f'`{_name(p)}`' for p in cf['rescued_with_budgets']) or 'none'} | "
            f"{', '.join(f'`{_name(p)}`' for p in cf['rescued_if_budgets_lifted']) or 'none'} |"
        )
    L += [
        "",
        "## Enabling-options ledger (all sites)",
        "",
        "Rules can only fail plans; plan options (edge types, drive modes, contact types, lubricants, "
        "reset modes, ...) are how plans pass. Each option is dated by the first commit that added its "
        "string to `schemas.py`, with the `detailed_verdict` of every plan in `plans/` that uses it. Read "
        "it next to the rule tables above: a version that adds bans for some readings and new options for "
        "others shows up in both.",
        "",
        "| Introduced | Field | Option | Plans using it (verdict) |",
        "|---|---|---|---|",
    ]
    for e in sorted(ledger, key=lambda e: (e["version"], e["field"], e["option"])):
        uses = ", ".join(f"`{_name(p)}` {v}" for p, v in sorted(e["plans"].items())) or "none"
        L.append(f"| {e['version']} (`{e['commit']}`) | `{e['field']}` | `{e['option']}` | {uses} |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
