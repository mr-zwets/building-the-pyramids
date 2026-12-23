# Review Request for `v4.25`

Written by Claude on 2026-12-23. Third-round agents and your review of `v4.24` led to 17 changes. [Decisions, what changed after the first run, and results](v4.25-decisions.md).

This is meant to be the last version before the engine is frozen. If you find nothing material, the next steps are the freeze and the sealed test.

## Please check

1. **Room to set blocks (fix 7)**, in `g6_throughput.py`. An open channel now takes `w² tan(face) / (2 grade)` per road away from the platform. On plan `06b` the upper part drops from 376 to 92 blocks a day. Is that right, or should the setting crews be allowed to stand in the road? **This changes the prediction for the sealed test the most.**
2. **Opposite roads of a single channel (fix 2)** in `g2_geometry.py`: the other side is taken to be half a turn lower, and only the part of its opening that reaches this height counts.
3. **The weighting of narrow lanes (fix 13)** in `stochastic.py`. It is one of the few changes that help plans.
4. **The Minimalist's plan** (`plans/agent-runs/2026-12-23-minimalist-one-rubble-ramp`) is now the best we have. Please try to break it: the 34 m wide ramp at 18%, the 16.6 m pads, two sledges turning at once.
5. **The Red Pyramid result** ([rules and result](red-pyramid-test-rules.md)). Is anything claimed that the test cannot carry?
6. **The changed [draft for the sealed test](blind-test-predictions-draft.md)**, above all the rule for which building time is compared.

Please do not look for or open the Figshare files. Say for each finding whether it changes the outcome of an archived plan.
