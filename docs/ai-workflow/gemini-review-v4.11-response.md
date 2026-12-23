# Response to the Gemini Check of `v4.11`

Written by Claude on 2026-12-23. Check: [gemini-review-v4.11.md](gemini-review-v4.11.md). **Decisions were written before any plan was run with the fixes.**

| Point | Reproduced? | Decision for `v4.12` |
|---|---|---|
| Levers without a return lane run at 42% speed in G6 | Yes: the lever plan goes from 41.6 to 95.0 years if it declares no return lane. Levers bring nothing back down | **Fix** for levers and water locks, as in the 2D check |
| Granite ramp that starts outside but runs into the body (`NOVEL_EDGE`) is missing from quarry and width checks | By reading the code | **Fix** with one function for G1, G2 and G7 |
| Granite ramp charged for wetting even on dry sand | Yes: 305.9 m³ a day either way | **Fix** |
| A block ramp on another side counts as the granite's south ramp | Yes: 0 m³ blocked | **Fix**: only a south ramp counts |
| Loose ramp sides use two slopes, 5.4% apart | Yes | **Fix**: one slope everywhere |
| Rope friction missing for oxen and elephants, and for novel machines hauled directly by people | Yes: 25 oxen pass where 38 are needed | **Fix** |
| Ground pressure under loose ramps uses the full height | By reading the code | **Fix**: height at the base edge |
| Rope posts in a stone-walled ramp filled with loose stone are not flagged | By reading the code | **Fix**: becomes a condition. This will add one to the Traditionalist |
| Rope thickness still judged for levers and water locks | Yes | **Fix** |
| Megalith corridor narrower than one file | By reading the code | **Fix**: at least one file |

## The block shape

Gemini calls the Khufu block sizes a data bug. The cause is simpler: `courses.csv` has no block length or width, so the code fell back on a default of 2.2 x 1.3 m. We wrongly called that the
site file's number. The block masses were generated from a **square footprint** (`scripts/generate_khufu_courses.py`), 1.85 m² at the base and 0.8 m² near the top, at 2,300 kg/m³.
So 140 of 210 courses, the square-footprint count, is the one that fits our own data. The footprint itself has no source. The 2.2 x 1.3 m default is now used only for turning space, where it is the
stricter choice, so it stays.

## Finding 2: levers on narrow steps

Gemini accepts four of the five conditions and still disagrees on this one. **Its argument is good:** a ramp on the sloping face fails unless the plan declares how it is held, while levers on steps too
narrow for the block pass without declaring any staging. That is not consistent.

**Our proposal:** the same rule for both. A plan would declare staging for its levers. Without it, a step under half the block's depth fails; with it, the staging is a condition. With square footprints this
would affect, as the plans stand:

| Plan | Lever courses | Steps under half the block |
|---|---:|---:|
| Levers with a granite ramp | 210 | 140 |
| Dreamer | 24 | 14 |
| Inheritor (already blocked) | 15 | 5 |
| Engineer, Traditionalist | 10, 8 | 0 |

This changes what a verdict means, so the project owner decides. **Not changed in `v4.12`.**
