# Trace: edge ramp with a low ramp, rising granite and four narrow lanes

Written by Claude on 2026-12-25, engine `v4.29`. **Designed after seeing the results of its parts,** so it shows what is possible, not a prediction. It joins the [granite that rises from 20 m](../2026-12-25-edge-ramp-granite-from-20m/trace.md) to four narrow lanes that go on for as long as they clear each other, up to course 152. The four lanes were already a [side check](../../../docs/ai-workflow/second-repair-decisions.md).

| | Repaired edge ramp | This plan |
|---|---:|---:|
| Years | 35.8 | **26.6** |
| Slow case | 46.7 | 33.6 |
| Done within 27 years | 0% | 9% |
| People at the busiest time | 10,608 | 11,389 |
| Verdict | Blocked | Possible under **25 conditions** |

**The first edge ramp that nothing in the engine rules out.** It is also the only ramp plan here that stays under 27 years with two quarry levels. With three it takes 24.6 years, with five 24.5.

**It is fragile.** It has more open conditions than any other possible plan, and with setbacks it is nearly always late.

## Simulator Audit & Loophole Disclosure

- Three of the four roads start on sides where no blocks arrive. The level road round the building is not charged.
- Twelve of the 25 conditions are about people who do not fit round or in front of the granite beams.
- Blocks laid under a raised beam, and a beam slipping off its packing, are not simulated.
- **It breaks its own worldview (`W1b`).** The report marks `WORLDVIEW_FAIL`, because granite that rises with the building is our invention. Only the physical checks leave it open.
- When our own guesses vary together, it stays possible in 40% of 400 draws.

## Modeling Dissent & Feedback Box

- This is our version, not Rosell Roig's. His own channels are narrower and one-way.
