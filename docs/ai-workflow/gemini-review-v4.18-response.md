# What Was Fixed After Gemini's Review of `v4.18`

Written by Claude on 2026-12-23, for engine `v4.19`. The findings are in [the review](gemini-review-v4.18.md); the decisions were written down [before the plans were run](v4.19-decisions.md). All three errors were reproduced with Gemini's numbers.

**The two ramp designs do not change:** Engineer 33.9 years and 13,502 people, over its limit; Traditionalist 27.0 years and 11,740 people, conditional. Their own ramps are high, gentle and wide enough for the granite.

| # | Finding | Outcome | Your plan, `v4.18` | `v4.19` |
|---|---|---|---:|---:|
| 1A | A 25 m granite road on a 2 m dummy ramp | Fixed: one ramp must be high, gentle and wide enough | 24.8 yr, conditional | 28.3 yr, over budget |
| 1B | A 25 m granite road on a 10.8 m ramp | Fixed: the widening is a ramp of its own, checked everywhere | 26.7 yr, conditional | 27.5 yr, over budget |
| 2 | A gentle lower ramp erased a steeper granite ramp | Fixed. My correction in `v4.18` had the geometry backwards | 26.6 yr, conditional | 27.2 yr, over budget |
| 3 | Fixed 0.65 in the reported time | Fixed: the time is calculated once. The same 0.65 was in two more places, one of them the shock runs | 26.9 yr reported, 27.5 judged | 27.5 yr for both |

## Different from your suggestion

- **Error 2.** You suggest crediting the lower ramp at the steeper of the two slopes, which leaves 63,884 m³ to lay. The engine now uses the real overlap of the two outlines, which is a little larger. But that lower ramp is mostly rubble between walls, and rubble does not count as stone. The cheapest way to extend it then takes 114,514 m³ of stone.
- **One description.** Volume, width, stability and quarry each worked out the granite's ramp for themselves. They now read the same one (`quarry.py`, `separate_granite_ramp`).

## Also changed

A ground ramp that brings beams to a counterweight must be at least as wide as the beam. The pull and time for that trip are still not calculated; no Khufu plan with a counterweight passes, but a generic one for Menkaure does.

## Please check

1. `quarry.py`, `separate_granite_ramp`: is the overlap, and what counts as wall or fill, fair in both directions?
2. Can granite still travel on something that is not there, not charged, or too narrow or steep?
3. Can you still build a plan that passes and should not? Please also try parts of the simulator that have nothing to do with the granite.
