# Committed Reports

Deterministic, reproducible simulation reports generated directly from the CLI.

| File | Command | Contents |
|---|---|---|
| [phase4-baseline-matrix.md](phase4-baseline-matrix.md) | `uv run pyramids phase4` | Full 16-plan coupled Engine 1 + Engine 2 + Micro-DES + 100-seed Monte Carlo comparison, 3×3 T3 primitive survival fractions, top shadow-price levers, 2×3 concordance, and 2,000-point Pareto sweep summary |
| [phase4-pareto-frontiers.json](phase4-pareto-frontiers.json) | `uv run pyramids phase4` | Machine-readable JSON backing `phase4-baseline-matrix.md` for plotting and Phase 5 agent benchmarking |
| [phase5-agent-leaderboard.md](phase5-agent-leaderboard.md) | `uv run pyramids phase5` | Phase 5 Dual-Mode Pharaoh Agent leaderboard (Mode A Blind, Wildcard W6, Mode B Strict W1a) plus Mode A Monotonic Tightening Ratchet frontiers |
| [phase6-cross-site-matrix.md](phase6-cross-site-matrix.md) | `uv run pyramids phase6` | Phase 6 Cross-Site Validation across 11 monuments (7 Egyptian pyramids, the Giza temples, Baalbek, Puma Punku, Sacsayhuamán) |
| [phase6-cross-site-results.json](phase6-cross-site-results.json) | `uv run pyramids phase6` | Machine-readable JSON backing `phase6-cross-site-matrix.md` across all 11 sites × 4 archetypes |
| [novel-insights-experiments.json](novel-insights-experiments.json) | `uv run python scripts/run_novel_insight_experiments.py` | Counterfactual, sensitivity, minimum-workforce, rope-limit, ramp-seating and 200-draw T3 Monte Carlo experiments backing `docs/key-insights-and-caveats.md` |
| [constant-sensitivity-audit.md](constant-sensitivity-audit.md) | `uv run python scripts/constant_sensitivity_audit.py` | One-at-a-time `x0.75 / x1.25` perturbation of all numeric literals in the Engine 1 gate modules + `supply.py`, and all engine constants, over the Khufu plans: verdict flips, duration and headcount effects, per-plan fragility (`+ .json`) |
| [constant-sensitivity-audit-10pct.md](constant-sensitivity-audit-10pct.md) | `uv run python scripts/constant_sensitivity_audit.py --factors 0.9 1.1 --out reports/constant-sensitivity-audit-10pct` | Same at `x0.9 / x1.1` (`+ .json`) |
| [constant-sensitivity-audit-joint.md](constant-sensitivity-audit-joint.md) | `uv run python scripts/constant_sensitivity_audit.py --joint 400` | 400-draw joint `±25%` Monte Carlo over the 37 contested constant groups: pass fraction, duration P10/P50/P90 and failure drivers per plan (`+ .json`); see `docs/contested-constants.md` |
| [rule-ablation-audit.md](rule-ablation-audit.md) | `uv run python scripts/rule_ablation_audit.py` | Every `*_violations.append` rule site in the Engine 1 gate modules + `supply.py`: minimal rescue sets per failing Khufu plan (all rules, and categorical only with budgets lifted), introducing commit per rule, version-vs-concordance table and per-version counterfactual (`+ .json`) |
