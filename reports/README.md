# Committed Reports

Deterministic, reproducible simulation reports generated directly from the CLI.

| File | Command | Contents |
|---|---|---|
| [phase4-baseline-matrix.md](phase4-baseline-matrix.md) | `uv run pyramids phase4` | Full 16-plan coupled Engine 1 + Engine 2 + Micro-DES + 100-seed Monte Carlo comparison, 3×3 T3 primitive survival fractions, top shadow-price levers, 2×3 concordance, and 2,000-point Pareto sweep summary |
| [phase4-pareto-frontiers.json](phase4-pareto-frontiers.json) | `uv run pyramids phase4` | Machine-readable JSON backing `phase4-baseline-matrix.md` for plotting and Phase 5 agent benchmarking |
| [phase5-agent-leaderboard.md](phase5-agent-leaderboard.md) | `uv run pyramids phase5` | Phase 5 Dual-Mode Pharaoh Agent leaderboard (Mode A Blind, Wildcard W6, Mode B Strict W1a) plus Mode A Monotonic Tightening Ratchet frontiers |
