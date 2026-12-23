# Response to the Gemini Check of `v4.13` and `v4.14`

Written by Claude on 2026-12-23. Check: [gemini-review-v4.14.md](gemini-review-v4.14.md). **Decisions were written before any plan was run with the fixes.** All four points were confirmed in the code.

| Point | Decision for `v4.15` |
|---|---|
| The what-if "ramps keyed to the face" silently assumed staging too, so experiment 10 credited the seating with what the staging did | **Fix. Our choice was wrong.** The two assumptions are separate again. Experiment 10 assumes staging at every strength, 0 included, and says so |
| Step depth uses the pyramid's average slope, not each course's own (Bent Pyramid: 62 steps missed) | **Fix**, for the tipping rule and for the 1.05 m condition |
| A default block width can still pass for site data if a site is saved and reloaded | **Fix.** The width is empty unless the site gives one. The 1.30 m default is used only for turning space |
| The Engineer and Traditionalist pass because of assumed heights for the lost top courses | **Agreed, a limit of the data.** Not changed; now stated where the results are |

## The lost top courses

Courses 202 to 210 no longer exist. `scripts/generate_khufu_courses.py` divides the missing 7.8 m over nine courses of about 0.87 m, while Courses 186 to 200 are 0.55 m high. If the lost courses were as thin as
those below them, a block there would rest on 47 to 48% of its depth, and both plans would also need declared staging. Their verdicts therefore rest on an assumption that nobody can measure directly.
