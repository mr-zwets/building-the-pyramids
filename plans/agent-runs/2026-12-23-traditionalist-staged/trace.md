# Trace: The Traditionalist's Plan With Scaffolding for Its Levers

Made by Claude on 2026-12-23 from [`2026-12-22-strict-w1a-traditionalist`](../2026-12-22-strict-w1a-traditionalist/trace.md). Only `plan_id` and `step_staging` differ. The design and its limits were
[written first](../../../docs/ai-workflow/staged-levers-design.md); they were not changed after the calculation.

## Why

The original is possible only with the heights assumed for the lost top courses. With courses as thin as those just below, blocks would tip off its lever steps.

## What was added

Timber cribs on the steps below each lever step make a platform at least 1.28 m deep.

| Check | Result | Limit |
|---|---:|---:|
| Timber, everything bought twice | 144 m³ | about 24,000 m³ still available |
| Extra time if all other work stops | 0.72 years | |
| Total time with it / P90 | 19.4 / 24.6 years | 27 years |
| Highest bending stress in a beam | under 3.3 MPa | 30.4 MPa |
| Highest bearing stress | under 0.22 MPa | 1.80 MPa |
| Same result with thin top courses | yes | |

Reproduce: `uv run python scripts/step_staging_design.py`.

## Simulator Audit & Loophole Disclosure

- **Any text clears the staging rule.** `src/pyramids/engine1/g2_geometry.py` only checks that `step_staging` is not empty. A plan can write "scaffolding" there without designing it.
- **The simulator charges nothing for it.** The years in `report.json` leave out the 0.72 years and 144 m³ above.
- **The original's conditions all remain**, including the one that says the scaffolding is not designed or charged. It cannot see this calculation.

## Modeling Dissent & Feedback Box

- **Not checked:** whether cribs up to two courses tall stay upright when levers push sideways, how they are tied to the face, and wind.
- **The wrap-around ramp ends at Course 202, next to the first lever step.** How its end and the cribs fit together was not drawn.
- **No source:** the labour per cubic metre, the timber share of a crib and the number of builders. They are set on the unfavourable side.
- **No trace is known.** Cribs could leave wear or dust from timber on the upper casing, but those courses are lost.
