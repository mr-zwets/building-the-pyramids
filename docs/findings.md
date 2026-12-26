# Findings Log

> **Chronological Development Log:** This file records dated findings across Simulator `v1 → v4.30` as
> each phase was built, so earlier entries reflect earlier engine versions (before Hard Realism,
> v2 red-team physics, and later AI-audit fixes). **For current, reconciled
> numbers, counterfactuals, and caveats, see [key-insights-and-caveats.md](key-insights-and-caveats.md)
> and the live generated tables in [reports/](../reports/README.md).**

Dated findings from closed-form bounds and simulation runs that refine what we believe about
Khufu's construction bottlenecks. Every entry states the exact commands and inputs that produced it.

---

## 2026-12-26 — `v4.30`: Six Errors From Two Gemini Reviews

- **What.** Two separate Gemini reviews of `v4.28` and `v4.29`, [checked point by point](ai-workflow/gemini-review-v4.29-response.md), [fixes written down before running](ai-workflow/v4.30-decisions.md).
- **Main plans 0 to 0.2 years faster:** steep ramp 20.8 (was 20.9), rubble ramp 23.4 (23.5), leaning ramp 26.1 (26.2), ledge ramps 28.0. A quarry level opens a little sooner, because the strip above it holds 12% waste. No verdict and no order changes.
- **The most serious error changed no result.** Hauling the granite up a ramp to a handover height took no time; it now takes 0.43 years. Both reviews expected the edge ramp with four lanes to become 0.15 to 0.43 years slower, and one had it pass 27. It takes 26.6 as before: at 20 m the builders are waiting for the quarry anyway.
- **Granite that rises from the ground: 40.4 years** (was 40.7), because its cutters also work while the first ramp is built. The two plans with granite from 20 m need about 530 people fewer.
- **One finding was wrong:** waits for levers and for the quarry are not added up. A test records it.
- **Reproduce:** `uv run pyramids phase5`, `uv run python scripts/quarry_levels_opening.py`, `uv run pytest tests/test_v430_gemini_review.py`.

## 2026-12-26 — What Sets the Pace at Each Height

- **What.** Gemini asked which limit binds at which height. The page data now splits the laying time of each 10 m into waiting for stone, getting blocks up and laying them, and stops (granite and changes of method).
- **Low down, stone.** In 9 of the 12 plans on the website the crews wait for the quarry in every band up to at least 40 m; human counterweights do so up to 30 m. The steep ramp, with five levels, hardly waits at all (0.1 of 17.7 years).
- **Higher up, the road.** Above 70 m no plan waits for stone. Over the whole height getting blocks up and laying them takes more of the time than waiting in all 12.
- **Caution.** In the sealed test the engine got the pace by height of an edge ramp wrong. This shows what binds in the model, not what bound Khufu's builders.
- **No engine value, limit or verdict changed.**
- **Reproduce:** `uv run python scripts/page_timeline_data.py` (field `limits`, years per 10 m).

---

## 2026-12-25 — Thicker Egyptian Ropes Are Described Than We Said

- **Wrong until now:** our text called 6.4 or about 8 cm the thickest Egyptian rope reported. [Wendrich (2008)](https://link.springer.com/rwe/10.1007/978-1-4020-4425-0_8686) describes papyrus ropes of up to 16 cm. Astra 6.3 found this in a fact check of the website.
- **What we do not know:** their date, find spot and strength. We saw the passage only as an extract, not the full article.
- **What changes:** the wording is now "the thickest Egyptian rope we can date". No limit, plan or result changes: ropes above 8 cm stay allowed up to 11 cm and are still labelled as unattested.

---

## 2026-12-25 — Second Brainstorm: The Bottleneck Sits Where the Ramp Ends

- **What.** Astra attacked our results; two of its points were [decided and run](ai-workflow/brainstorm-2-decisions.md) on `v4.29`.
- **The steep ramp's top is slow because of its road.** At 101 m the possible traffic falls from 288 to 107 blocks a day. Two roads instead of one, for as long as they fit, give 19.9 years instead of 20.9, in time in 90% instead of 78% of the runs.
- **Granite that rises from 20 m** instead of the ground: 35.6 years instead of 40.7, because nobody waits for the beams.
- **With four narrow lanes as well: 26.6 years and possible under 25 conditions,** in time in 9% of the runs. The first edge ramp that nothing in the engine rules out. It was designed after seeing the results.
- **Reproduce:** `uv run pytest tests/test_second_brainstorm.py`, `uv run pyramids phase5`.

## 2026-12-25 — `v4.29`: Quarry Levels in Turn, Rolling Blocks, Rising Granite

- **What.** Three ideas from a brainstorm with Astra, [fixed before running](ai-workflow/v4.29-decisions.md).
- **Quarry levels open one after another.** The rubble ramp takes 23.5 years instead of 22.1 (in time in 50% instead of 69% of runs), the leaning ramp 26.2 instead of 25.5, the ledge ramps 28.0 instead of 27.7; the steep ramp stays at 20.9. The order stays the same. The Red Pyramid takes 14.6 years instead of 13.1.
- **Blocks that roll up the steep ramp: 64.2 years instead of 20.9.** The rope over the top halves the pull and doubles the walk, and the crew stops every 15 m. With an endless rope, never tried at full size, 26.0. My expectation of less labour per block was wrong.
- **Granite that rises with the building: 40.7 years instead of 35.8** in the edge ramp. Its corners no longer block it. But all beams must be ready before the first course, which costs 5.1 years.
- **Correction.** The brainstorm said that uneven lifting could break a beam, and that 138 people could raise one. It bends to about 1 MPa against 10 or more, and takes 242 people.
- **Reproduce:** `uv run pyramids phase5`, `uv run python scripts/quarry_levels_opening.py`, `uv run pytest tests/test_v429_quarry_rolling_rising.py`.

## 2026-12-25 — The Engine Opens All Quarry Levels on Day One

- **Error in favour of some plans.** Astra asked whether extra quarry levels are too cheap. They are: a plan with five levels has them from the first day, without digging down to them.
- **Size.** If each level opens a year after the one before, the rubble ramp takes 23.8 years instead of 22.1 (in time in 48% instead of 71% of runs), the leaning ramp 26.3 instead of 25.5, the ledge ramps 28.1 instead of 27.7 and the steep ramp 21.1 instead of 20.9. The order stays the same.
- **In the engine since `v4.29`,** see the entry above. The numbers here are from the first side script with a fixed gap.
- **More:** [the brainstorm and its checks](ai-workflow/brainstorm-2026-12-25.md). The script `scripts/quarry_levels_opening.py` now varies the size of the strip instead.

## 2026-12-25 — The Last Three Overlapping Roads, Repaired by the Same Rule

- **What.** Three plans on the illustrated page still had an open road that cuts into itself. They got the repair of `v4.26`, with the two gaps in that rule filled [before running it](ai-workflow/second-repair-decisions.md).
- **Stone ramp, then a long channel:** 35.3 years (`P90` 45.0) instead of 34.8. Still far too late.
- **Edge ramp `06b`:** 35.5 years (46.4) instead of 24.1. One lane replaces four roads from course 110. Its granite beams still cannot turn.
- **Human counterweights:** 28.9 years (39.4) instead of 19.8, with 26,031 people for a limit of 25,000.
- **The rule decides much of this.** If four narrow roads go on as long as they clear each other, the edge ramp takes 26.6 years and the counterweights 23.1.
- **No verdict improves to possible.** The counterweights are no longer blocked by geometry, but too late and too large.
- **Reproduce:** `uv run pyramids phase5`, `uv run pytest tests/test_second_repair.py`.

## 2026-12-24 — What the Headcount Counts, Split by Job

- **Meaning.** `peak_total_headcount_required` is everyone on site at the same time in the busiest stretch, camp and guards included. It is not the number of different people who took part: crews that rotate make that number larger, and no source gives the share that rotated.
- **New field.** `headcount_by_job` in the engine 2 report splits it into ten jobs. A test checks for every plan that they add up. No result changes.
- **One steep ramp, repaired (17,483 people):** 5,616 cut stone with their helpers, 1,135 haul it to the site, 2,651 raise and lay it, 1,286 build ramps, 849 work on casing and granite, 520 are on boats, and 5,426 run the camp, guard, and carry water.
- **The peak is not typical.** In that plan cutting, hauling, laying and ramp building take 10,688 people at the busiest point and 6,519 on average over the years of laying.
- **Forced labour proves nothing here.** With `coerced_slaves` the outside-ramp plan (strict W1a) takes 39.9 instead of 29.9 years. That follows from the assumed output (0.68 times) and rework (12%), which have no source.
- **Command:** `uv run python scripts/page_timeline_data.py` (also gives the end year of every layer, for the 3D view on the illustrated page).

## 2026-12-24 — `v4.28`: The Sledge Runs in the Middle of Its Lane

- **Why now.** Small points from Gemini's last review waited until the sealed test was done. Nothing here is fitted to that test.
- **One steep ramp, repaired:** 20.9 years (`P90` 28.6, in time in 78%) instead of 20.2. With the sledge in the middle, two of the five files of people in a lane walk on steps instead of three. It stays the fastest possible plan with simple means.
- **No verdict changes.** The Minimalist (22.1) and the leaning ramp (25.5) move by less than 0.1 years.
- **One of Gemini's points is not an error:** where one open road becomes four, the next road above is always at least one side away. A test records it.
- **Field test:** the [outcomes per corner time](field-test.md) are worked out again. At 1 minute all four main plans fit in 27 years; at 4 only the steep ramp does.
- **More.** [Decisions](ai-workflow/v4.28-decisions.md). Reproduce: `uv run pytest tests/test_v428_small_corrections.py`, `uv run pyramids phase5`, `uv run python scripts/field_test_stakes.py`.

## 2026-12-24 — Correction: There Is No Proven Wall at 200 to 250 Tonnes for Hauling by People

- **What we said.** Finding 4 on the insights page: people alone cannot haul blocks above about 200 to 250 tonnes; 0 of 56 cases pass at 400 and 800 tonnes.
- **What is true.** On the present engine 33 of 56 pass at 400 tonnes and 33 at 800, all under the condition that more people pull one stone than our crowding limit allows. That limit has no firm source and became a condition in `v4.6`. The page was not updated for that.
- **What stays.** Up to about 130 tonnes most cases fit within the limit; from 200 tonnes none does.
- **Also redone:** Finding 3. The reference build takes 29.9 years, not 18.9. Its message stands: quarry faces and working time matter, extra people and a canal hardly do.
- **Reproduce:** `uv run python scripts/run_novel_insight_experiments.py`.

## 2026-12-23 — The Pull per Person Is Not Why Our Times Are Longer

- **Question.** After the sealed test: we let a person pull 120 N, Rosell Roig 200 to 300 N. Does that explain our longer times?
- **No.** With 300 N our stacking time for his 7 degree design drops from 15.8 to 14.9 years; his is 13.7. Our own four main plans change by about 2 years at most, and three of them get slower, because people who pull harder walk more slowly. They need 6 to 12% fewer people.
- **What does.** We count about 78% of the working day, he counts all of it, and our lowest blocks are heavier. The gap between sledges is nearly the same, 235 against 240 seconds.
- **The number stays at 120 N.** No new measured daily pull was found.
- **Most worth measuring:** the time per corner (1 minute instead of 2 gives 11.1 years) and the share of the day really worked. Neither has a source.
- **More.** [Rules and results](ai-workflow/pull-decisions.md). Reproduce: `uv run python scripts/pull_and_time_check.py`.

## 2026-12-23 — The Sealed Test: the Engine Fails on Time and on Speed by Height

- **What it was.** Two computer models of the same edge ramp, ours and Rosell Roig's, compared once. The predictions were public before his results were opened. It says nothing about how the pyramid was built.
- **Time fails.** Our stacking times are 13 to 23% longer than his, 20 to 28% with the channels filled in. The limit was 20% for every design. Always answering 16.5 years would have done better than our times with filling.
- **Speed by height fails.** We said almost equally fast everywhere (ratio 0.99); his top is slower than his base (0.70).
- **The passes are weak:** haulers per block (same formula, not blind), stone by height (same pyramid), order of two slopes, and one test passed by a hair.
- **What changes.** Every building time gets the warning that times for edge ramps were off by 13 to 28% against his model. We make no claim about which height is slowest on edge ramps.
- **The test was weaker than hoped.** His time is blocks times a fixed 4 minutes, not a traffic simulation. How we draw his roads moves our time by more than the margin of the test.
- **More.** [Results](ai-workflow/sealed-test/results.md). Reproduce: `uv run python scripts/sealed_test.py compare docs/ai-workflow/sealed-test/scored/predictions.json docs/ai-workflow/sealed-test/results.json docs/ai-workflow/sealed-test/seals.json` on `6f9e587` with the three result files added.

## 2026-12-23 — `v4.27`: Steps Do Not Help the Whole Crew, and the Roads of Missing Stone Are Too Slow

- **Two errors found by Gemini.** On stepped ramps the whole crew pulled as if on steps, although part of it walks on the wet strip under the sledge. Where two open roads become one, the road above gained height it does not have.
- **One steep ramp, repaired:** 20.2 years (`P90` 28.0, in time in 83%) instead of 19.1. It lies between 19.1 with steps for all and 22.9 without any. It stays the fastest possible plan with simple means.
- **Sequencer, repaired:** 32.7 years, too late. The repair of `v4.26` rested on the second error; the same rule was applied again and not tuned.
- **Four later designs now fit under conditions:** the steep ramp, the Minimalist (22.1), the leaning ramp (25.5) and the invented hide cushions (17.4).
- **More.** [Decisions](ai-workflow/v4.27-decisions.md), [review](ai-workflow/gemini-review-v4.26.md), [response](ai-workflow/gemini-review-v4.26-response.md). Reproduce: `uv run pytest tests/test_v427_steps_and_changing_roads.py`, `uv run pyramids phase5`.

## 2026-12-23 — `v4.26`: Open Roads Cut into Themselves Near the Top, and Need a Narrow Lane There

- **Error found by Gemini.** Corner pads are level, but the engine let open roads climb through them. All six archived designs with an open road overlap themselves near the top.
- **The methods survive.** One rule, fixed beforehand, replaced the road near the top by a single lane 4.2 m wide: one steep ramp 19.1 years (`P90` 26.2, in time in 94%), Minimalist 22.0 (29.6, 69%), Sequencer 23.6 (30.8, 49%), leaning ramp 25.4 (31.9, 21%). None was tuned.
- **What changes in our view.** The plan with one steep stone ramp is now the fastest with simple means; the Minimalist loses its lead. Above roughly 105 to 130 m, depending on the plan, an open road has room for only one narrow lane.
- **Room beside open roads** was subtracted twice where they overlap. No archived verdict depended on it, but the prediction for the sealed test did.
- **Entry below:** its figures for the Minimalist and the leaning ramp are from `v4.25`.
- **More.** [Decisions](ai-workflow/v4.26-decisions.md), [review](ai-workflow/gemini-review-v4.25.md), [response](ai-workflow/gemini-review-v4.25-response.md). Reproduce: `uv run pytest tests/test_v426_winding_road.py`, `uv run pyramids phase5`.

## 2026-12-23 — `v4.25`: The Red Pyramid Fits Its Dates, and a Simple Plan Does Best

- **Red Pyramid.** Rules were fixed first. A stone ramp builds it in 13.1 years with 17,256 people and lays 72% of the stone in four years; with 12,161 people 17.2 years and 52%. Marks on its blocks are read as about 17 years or 10 to 11, and as some 30 courses in four years. The dates are possible in the engine. It was not blind, and the unknown workforce and quarry front (900 m, apparently copied from Giza) decide the result.
- **Minimalist.** A rubble ramp to 65 m, one open channel and 683 blocks by lever: 19.0 years, `P90` 24.4, 19,954 people, 7 conditions, 90% of 400 joint draws, in time in 99% of shock runs. No earlier plan combines these.
- **Ropes over the edge, pulled by oxen:** blocked as drawn (3,216 oxen needed, 3,000 kept).
- **Fixes.** 17 errors, found by the four agents and Gemini. The leaning ramp needed its channel to end two courses lower: 25.9 years, `P90` 32.0, 39%, 18% in time.
- **The stand-in for the sealed test moved a lot,** from 18.9 to 20.9 years and from a speed ratio of 0.92 to 0.22 near the top. The data are still unopened.
- **More.** [Decisions](ai-workflow/v4.25-decisions.md), [Red Pyramid](ai-workflow/red-pyramid-test-rules.md). Reproduce: `uv run pytest tests/test_v425_third_pharaoh_round.py`, `uv run python scripts/red_pyramid_forward.py`, `uv run pyramids phase5`.

## 2026-12-23 — `v4.24`: A Ramp That Leans on the Pyramid Stands Up, but Saves No Time

- **Question.** Can a ramp that leans on the pyramid but stands on the ground replace the ledge ramps, which need a joint nobody has found?
- **It stands.** Two sliding wedges give a safety factor of at least 1.2 without any joint, if the foot is wide enough: up to 83 m outside the base for a road at 86 m.
- **It costs too much stone.** It takes 1.05 million m³ (1.55 million with the other temporary works). At equal quarry benches the same plan takes 25.6 years with it and 25.8 without. The Traditionalist takes 23.4.
- **Best plan:** 25.6 years, `P90` 31.6, 15,417 people, 12 conditions, 43% of 400 joint draws, in time in 22% of shock runs. Once round from the ground (37 years) and with levers above the leaning ramp (55) are far too slow. 203 variants were run.
- **A rule changed after the first runs, in this plan's favour:** fill below the start of its road now comes up the stone ramp. Before, the best plan of this kind took 44 years.
- **Expectation that failed.** I expected levers above the leaning ramp to work and the time to land near 27.7 years. Levers there take 32 years.
- **More.** [Decisions and results](ai-workflow/v4.24-decisions.md). Reproduce: `uv run pytest tests/test_v424_leaning_ramp.py`, `uv run pyramids phase5`.

## 2026-12-23 — `v4.23`: Six More Errors Fixed, No Design Changes Its Outcome

- Gemini's review of `v4.22` found six errors. All were reproduced and accepted; one reopened a finding we had rejected. No design of the agents moves by more than 0.04 years. The Sequencer needs 15,692 people instead of 15,512.
- **More.** [Decisions and results](ai-workflow/v4.23-decisions.md), [response](ai-workflow/gemini-review-v4.22-response.md). Reproduce: `uv run pytest tests/test_v423_gemini_review.py`.

## 2026-12-23 — `v4.22`: One Unsourced Gap Is Worth Five Years, and the Sequencer Only Just Fits

- **What was wrong.** Gemini reported eleven findings on `v4.21`. Ten were accepted in full or in part and one was rejected, with the reasons written down. Some errors made plans look better, others worse.
- **Engineer with one steep ramp:** 24.1 to 19.0 years, `P90` 26.6, 17,652 people, 74% of 400 joint draws. Crews walking back with empty sledges had to keep the 25 m gap meant for a loaded sledge that breaks loose. They now keep 10 m (5 to 25). Nobody has measured this; at 25 m the plan still takes 24.2 years.
- **Sequencer:** 21.1 to 26.3 years, `P90` 32.2, 37%. Its levers work on the one side where its last road ends (4.8 years), and its corner pads shrink while the roads are filled (0.4). It is done within 27 years in 12% of the runs with setbacks.
- **Unchanged in outcome:** Engineer 35.2 years, Traditionalist 27.7 and Mason 31.2 (all over 27), Dreamer with air cushions 17.4 (16 conditions).
- **A loophole closed.** One course of tunnel below the levers opened all four sides to them and brought the Mason to 26.2 years. It now takes 31.6.
- **Reading.** Three plans still fit 27 years under conditions, but only two with room for setbacks, and one of those is invented.
- **More.** [Decisions and results](ai-workflow/v4.22-decisions.md), [response](ai-workflow/gemini-review-v4.21-response.md). Reproduce: `uv run pytest tests/test_v422_gemini_review.py`, `uv run pyramids phase5`, `scripts/deadline_limits.py`.

## 2026-12-23 — `v4.21`: Ramps Must Carry Their Own Stone, and Both First-Round Ramp Designs Miss 27 Years

- **How it was found.** Four new design agents built plans on `v4.20` and reported errors, which led to 22 fixes. All were reproduced first. Sixteen of the errors had made plans look better than they were.
- **The biggest error.** The stone for a ramp never took up room on that ramp. For one straight ramp to the top, whose fill is over eight times the pyramid, that turns 79 years into 129.
- **Traditionalist:** 27.0 to 27.6 years, `P90` 34.8, 11,760 people. It no longer fits its 27 years. It stays possible in 46% of 400 joint draws, and is done in time in 4% of the runs with setbacks (35% for a limit of 30 years, 84% for 34).
- **Engineer:** 34.0 to 35.2 years, `P90` 44.8, 13,765 people, 12%. With two teams turning at once 27.6 years.
- **The new designs, as drawn:** Engineer with one steep ramp 24.1 years (5 conditions), Sequencer 21.1 (14), Dreamer with air cushions 17.4 (15), Mason 31.2 and over its limit.
- **Reading.** Three plans fit 27 years, but each rests on something nobody has shown: a 101 m dry-stone ramp, three sledges turning at once, or air cushions. The engine does not say which method was used.
- **More.** [Decisions and results](ai-workflow/v4.21-decisions.md). Reproduce: `uv run pytest tests/test_v421_pharaoh_round.py`, `uv run pyramids phase5`, `uv run pyramids phase4`, `scripts/deadline_limits.py`.

## 2026-12-23 — `v4.20`: Ten More Gaps Closed, and the Two Ramp Designs Hardly Move

- **What was wrong.** Gemini found ten errors, and all ten were reproduced. The worst: a plan passed without a single condition by lifting blocks 1.3 m wide through water shafts 0.51 m wide. Two of the ten had made plans look worse than they were.
- **Engineer:** 33.9 to 34.0 years, `P90` 43.4, 13,501 people, because filling its channels now counts rework and availability. It stays possible in 16% of 400 joint draws.
- **Traditionalist:** unchanged, 27.0 years, `P90` 33.6, 11,740 people, 52%.
- **Conditions added.** Tunnel roofs, water locks, and animals pulling round a bend have never been designed or tried in any plan here, so the plans now say so.
- **A mistake of our own, caught before the commit.** The new check on granite going to a machine first charged two plans for Khafre's 400-tonne stones twice for the same trip. A machine with its own slope is already checked from the ground up.
- **More.** [Decisions](ai-workflow/v4.20-decisions.md), [response to Gemini](ai-workflow/gemini-review-v4.19-response.md). Reproduce: `uv run pytest tests/test_v420_gemini_review.py`, `uv run pyramids phase5`, `scripts/deadline_limits.py`.

## 2026-12-23 — `v4.19`: Three Plans That Passed With a Granite Ramp Nobody Paid For

- **What was wrong.** Gemini built three plans that passed because the granite used a ramp that was too narrow, or got credit for stone in the wrong place. One error came from a correction made in `v4.18`. All three plans now fail, at 27.2 to 28.3 years for a limit of 27.
- **What it means.** The two ramp designs do not change. The granite's ramp had an error in three versions in a row, each time after a patch for one case. It is now calculated in one place.
- **The deadline has a margin too.** Khufu's reign is usually put at 23 to 29 years, with readings up to 46. At 34 years the Traditionalist is done in time in 84% of the shock runs and the Engineer in 10% ([table](sites/giza-khufu.md), `scripts/deadline_limits.py`). The reference stays 27.
- **More.** [Decisions](ai-workflow/v4.19-decisions.md), [response to Gemini](ai-workflow/gemini-review-v4.18-response.md). Reproduce: `uv run pytest tests/test_v419_gemini_review.py`.

## 2026-12-23 — `v4.18`: With One Sledge Team per Corner, the Engineer Is Too Slow Again

- **What was wrong.** Gemini found that the diagonal corner layout of `v4.17` leaves no room for the outer rope team, except in the lane for the empty sledges. It also built a plan whose granite climbed a 22% ramp as if it were 9%.
- **Engineer:** 25.4 to 33.9 years, `P90` 43.3, 13,502 people. With pads of 8.4 instead of 8.0 m two teams would fit and it would take 25.4, but nobody has shown that two teams can turn at once.
- **Traditionalist:** unchanged, 27.0 years, `P90` 33.6, 11,740 people; 27.7 with scaffolding, over its limit.
- **Robustness.** In 400 joint draws the Engineer stays possible in 17%, the Traditionalist in 52%.
- **Turning time.** The Engineer breaks 27 years above 1.0 minute per right angle, the Traditionalist above 2.0, the value we assume.
- **The corner decides.** This one rule has now turned the Engineer's verdict three times. A trial with a loaded sledge and its team would tell more than another change to the model.
- **Crews are smaller than usually estimated.** Both designs stay below the 15,000 to 25,000 estimated for the workers' town. Nothing was tuned to that range.
- **More.** [Decisions](ai-workflow/v4.18-decisions.md), [response to Gemini](ai-workflow/gemini-review-v4.17-response.md). Reproduce: `uv run pyramids phase5`, `scripts/turn_time_limits.py`, `scripts/constant_sensitivity_audit.py --joint 400`.

## 2026-12-23 — `v4.17`: Whether the Engineer Fits 27 Years Depends on Two Sledges Turning at Once

- **What was wrong.** Gemini found six errors in `v4.16`. Impossible granite routes passed, a 12-day sprint after each granite pause set the headcount, and the room a sledge needs in a corner had no source.
- **Engineer:** 33.6 to 25.4 years, `P90` 32.4, 13,703 people. Two sledges fit diagonally on its 8 m pads. If only one team can turn at a time it takes 33.9 years. Nobody has tested this.
- **Traditionalist:** 27.0 years, `P90` 33.6, 11,747 people; 27.7 with scaffolding, over its limit.
- **Fewer people.** Keeping the crew even after the granite saves about 4,300 and 3,200 people for 0.2 and 0.1 years.
- **Robustness.** In 400 joint draws the Engineer stays possible in 30%, the Traditionalist in 52%.
- **The quarry rate still decides.** From 0.13 to 0.35 m³ per worker-day the Engineer takes 31.8 to 19.3 years, the Traditionalist 34.7 to 19.7.
- **Turning time.** The Engineer now breaks 27 years above 2.5 minutes per right angle, the Traditionalist above 2.0, the value we assume.
- **Pace.** Both now lay 96,000 to 102,000 m³ a year, at the slow end of the 100,000 to 161,000 estimated for the Red Pyramid.
- **Oxen help less than reported.** On the Engineer's lower ramp 200 to 1,000 oxen save about 900 to 1,200 people and 3,000 save none. The earlier 3,700 to 5,200 came from the sprint (`scripts/oxen_on_the_lower_ramp.py`).
- **Changed after the first run:** levelling may not push a plan past its deadline. Without that the Traditionalist would take 27.1 years and fail.
- **More.** [Decisions](ai-workflow/v4.17-decisions.md), [response to Gemini](ai-workflow/gemini-review-v4.16-response.md). Reproduce: `uv run pyramids phase5`, `scripts/turn_time_limits.py`, `scripts/constant_sensitivity_audit.py --joint 400`.

## 2026-12-23 — `v4.16`: In Course Order, Neither Ramp Design Fits 27 Years Comfortably

- **What was wrong.** The engine compared total quarry time with total lifting time. Low courses wait for stone and high courses for the ramp, so the delays add up.
- **Result.** Traditionalist 18.7 to 26.9 years (27.6 with scaffolding), `P90` 33.2. Engineer 16.6 to 33.6, because only one sledge fits its corner pads; with 9 m pads 25.3, `P90` 31.8.
- **Robustness.** In 400 joint draws of the engine constants the Traditionalist stays possible in 52% and the Engineer in 2%. Before, 100 and 94%. The quarry rate, friction, pull and rope strength stay fixed in these draws.
- **The quarry rate decides.** From 0.13 to 0.35 m³ per worker-day the Traditionalist takes 34.4 to 19.5 years. The rate rests on two trials.
- **Turning time.** The Engineer breaks 27 years above 1.0 minute per right angle, the Traditionalist above 2.0, exactly the value we assume.
- **A hint that the model may now be too slow.** It lays 77,000 to 96,000 m³ a year. The Red Pyramid, about 1.7M m³, is dated by marks on its blocks to about 17 years, or 10 to 11 in a shorter reading: 100,000 to 161,000 m³ a year. It is lower and less steep, so this is a rough comparison; running it through the engine is still to do.
- **What it does not show.** That ramps could not do it. These are two fixed plans, and a one-metre change moves one of them by eight years.
- **More.** [Decisions](ai-workflow/v4.16-decisions.md), [effects and open points](ai-workflow/claude-review-v4.15-response.md).

Reproduce: `uv run pyramids phase5`, `uv run python scripts/turn_time_limits.py`, `uv run python scripts/constant_sensitivity_audit.py --joint 400`.

---

## 2026-12-21 — Phase 0 Closed-Form Bounds, Engine 1 Benchmark & Labor/Calendar Margins

**Reproduction commands:**
```bash
uv run pyramids bounds
uv run pyramids benchmark
uv run pyramids eval plans/baselines/10-wildcard-novel-cradle.yaml
uv run pyramids sensitivity
```

**Dataset & Config:** `evidence/sites/giza-khufu/` (E1 anchored to Petrie 1883, Cole 1925, Goyon
1978, Dash 2015, Lehner 1985), `evidence/primitives.yaml` (Fall et al. 2014, Stocks 2003, ASTM
C880, Wood Database), `supply_mode="infinite_base"`, central T3 primitives.

### 1. Datum-Split Gravity Energy Floor (Correcting Single-Datum Estimates)
- Coupled volume identity (`V_gross = 2.593M m³`, central `10%` bedrock knoll + `8%` voids) yields
  **`2.13M m³` / `4.97 Mt` of actually lifted masonry** (range `4.79–4.97 Mt`).
- Gravitational potential energy above pyramid base ($z = 0$) is **`1.95 TJ`** (`1.85–1.97 TJ`),
  *but* lifting local core stone out of the depressed Giza Main Quarry (`~15 m` avg depth) adds
  **`+0.70 TJ`** and lifting Tura casing + Aswan granite up the `43.5 m` Nile escarpment adds
  **`+0.09 TJ`** — raising the true stone gravity floor to **`2.74 TJ`** before friction or
  temporary earthworks.

### 2. Straight Ramp Volume Explosion & South Plateau Boundary Pinch
- A full-height straight south ramp (`H = 146.6 m`, `w = 12 m`) at `7–10%` grade requires
  **`1,466–2,094 m`** of run (overflowing the `~750 m` south plateau boundary) and
  **`15.0–22.0M m³`** of unretained fill (`5.8–8.5×` the pyramid itself).
- Even a *lower-only* straight ramp reaching Campbell's Chamber (`z = 65–71 m`) is tightly pinched
  against Giza topography: at `8.5%` grade, `H = 65 m` needs `765 m` (`OVERFLOW`); at `9.5%`
  grade to Course 90 (`z = 71.1 m`), run length is `748 m` vs. `750 m` (`G2 MARGINAL`,
  `margin = +0.002`). Reaching `z = 43 m` (King's Chamber floor, ~65% of volume) stays cleanly
  inside the plateau (`430–614 m`, `0.45–0.66M m³` unretained / `0.10–0.15M m³` retained).

### 3. The 60-Tonne Granite Lane-Packing Wall (Surprise Engine 1 Finding)
- Hauling a **60 t Aswan granite beam** up an `8.5–9.5%` ramp on lubricated tafla sleepers
  ($\mu_k = 0.18$) requires **`155–161 kN`** steady pull (`227+ kN` design surge) and an
  **`8.83 m`** minimum square 90° turning pad (vs. `3.76 m` for a `2.5 t` core block).
- At continuous human sustained pull (`190 N`/worker), that demands **`817–847` haulers** — which
  **physically cannot fit** inside an `8 m` ramp corridor (`~342` haulers max across `9` parallel
  rope files × `38` ranks).
- **Four physically viable escapes surfaced by Engine 1:**
  1. Widen the lower granite haulway to `12–14 m` + use intermittent **heave-and-chock peak burst
     pulling** (`380 N`/worker, slower cadence) — unlocks `02-hybrid-external-ramp` (**PASS**,
     `18.8 yr`, `0.75M m³` temp fill, `6.0 TJ`, `ATTESTED`).
  2. Hand off the 43 granite beams to a **Grand Gallery counterweight** — solves G5 cleanly in
     `04-houdin-internal-spiral`, `05-scheuring-counterweight`, and `10-wildcard-novel-cradle`
     (**PASS**, `18.9 yr`, `0.73M m³` fill, `4.9 TJ`, `NOVEL_COMPATIBLE`).
  3. Use **draft megafauna** (`~46` Atlas elephants at `3.5 kN` each in Green Sahara W2) — unlocks
     `09-green-sahara-elephants` (**PASS** in Engine 1 at `25.8 yr`; faces the 365-day
     forage/water burden in Engine 2).
  4. Use roller-reduced friction ($\mu \approx 0.11$) on a wide haulway.

### 4. Head-to-Head Engine 1 Benchmark Summary (`supply_mode="infinite_base"`)

| Plan | Physics Verdict | Est. Years | Temp Fill | Embodied Energy | Failing Gate(s) | Concordance |
|---|---|---:|---:|---:|---|---|
| `01-straight-ramp-full` | `HARD_FAIL` | 44.1 | 18.53M m³ | 22.5 TJ | G1, G2, G5, G6 | `ATTESTED` |
| **`02-hybrid-external-ramp`** | **`PASS`** | **18.8** | 0.75M m³ | 6.0 TJ | — *(G2 marginal)* | `ATTESTED` |
| `03-hatnub-steep-ramp` | `HARD_FAIL` | 23.9 | 0.27M m³ | 4.4 TJ | G5 *(60 t on 20% slope)* | `ATTESTED` |
| `04-houdin-internal-spiral` | `HARD_FAIL` | 39.2 | 0.37M m³ | 6.7 TJ | G6 *(1-lane tunnel choke)* | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | `HARD_FAIL` | 35.1 | 0.01M m³ | **2.7 TJ** | G6 *(2-track bulk choke)* | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | `HARD_FAIL` | 20.1 | 0.00M m³ | 4.8 TJ | G5 *(5 m channel granite)* | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | `HARD_FAIL` | 4.1* | 0.01M m³ | 2.3 TJ | G4, G5 *(60 t beams)* | `ATTESTED` |
| `08-water-lock-elevator` | `HARD_FAIL` | 60.1 | 0.01M m³ | **22.8 TJ** | G4, G5, G6 | `TENSIONED` |
| **`09-green-sahara-elephants`** | **`PASS`** | **25.8** | 0.67M m³ | 5.0 TJ | — *(G2 marginal)* | `TENSIONED` |
| **`10-wildcard-novel-cradle`** | **`PASS`** | **18.9** | 0.73M m³ | **4.9 TJ** | — *(G2 marginal)* | `NOVEL_COMPATIBLE` |

*\*See §6 caveat on pipelined multi-tier lever crew counts.*

### 5. Workforce Size, Shift Hours, Working Days & "Slaves vs. Professionals" Margins

Running `uv run pyramids sensitivity` on `02-hybrid-external-ramp` (`27 yr` cap) exposes a sharp
asymmetry between **headcount** and **corridor operating hours**:

| Parameter Swept | Simulated Results | Margin Tightness | Engineering Interpretation |
|---|---|---|---|
| **Workforce size** (`8.5 h/d`, `300 d/yr`) | `2k` → `24.7 yr` · `10k` → `21.2 yr` · `25k` → `19.2 yr` · `100k` → `18.1 yr` | **Wide on the ramp; tighter in quarries (Engine 2)** | Bulk stacking saturates at `16.5 yr` across the entire `2k–100k` sweep because ramp corridor headway caps throughput. Adding 75,000 extra people (Herodotus's 100k) shaves only `1.1 yr` off ramp earthwork while exploding camp/food/water overhead in Engine 2. |
| **Working days/year** (`25k`, `8.5 h/d`) | `120 d` → **`47.9 yr` (FAIL)** · `200 d` → **`28.8 yr` (FAIL)** · `250 d` → `23.0 yr` · `300 d` → `19.2 yr` · `350 d` → `16.4 yr` | **Tight** | Directly refutes flood-season-only building (`~120 d/yr` fails by >20 yr). Stacking must run year-round (`≥ ~220–250 d/yr`), using the 3–4 month *Akhet* flood to stockpile Tura/Aswan stone and surge quarry/earthwork crews. |
| **Shift hours/day** (`25k`, `300 d/yr`) | `5.0 h` → **`30.7 yr` (FAIL)** · `6.5 h` → `24.2 yr` · `8.5 h` → `19.2 yr` · `10.0 h` → `16.7 yr` · `12.0 h` → `14.4 yr` | **Tight & high leverage** | Unlike adding bodies to a congested lane, extending active corridor hours (e.g., **two staggered shifts** at dawn + late afternoon avoiding midday desert heat) scales daily throughput linearly without lane crowding. |

**"Slaves vs. Professionals" as physical variables (queued for Engine 2 / Phase 3):**
Rather than treating labor organization as sociology, Engine 2 models `labor_regime`
(`permanent_professionals` | `rotating_corvee_plus_pros` | `coerced_slaves`) through four concrete
physical mechanisms:
1. **Sustained power & nutrition:** Undernourished/coerced labor drops continuous mechanical power
   (`45–65 W` vs. `80–100 W` for prime-beef/bread/beer-fed artisans evidenced at Heit el-Ghurab).
2. **Skill, dressing tolerances & rework/MTTR:** Unskilled/coerced crews raise stone breakage rates
   on `0.5 mm` casing joints and increase ramp-jam/rope-snap recovery times (`MTTR`).
3. **Overseer tax & 365-day camp cost:** Coerced labor requires non-productive guards and 365-day
   feeding/housing; rotating agricultural *phyle* conscripts return to farms 8–9 months/year.
4. **Multi-shift scheduling (`shifts_per_day`):** Smaller professional crews running staggered shifts
   can outperform giant single-shift crowds on congested corridors.

### 6. Hydrostatic Paradox & Phase 2 Calibration Notes
- **Hydrostatic & Water-Energy Paradox:** Even at `15 m` water head, a `4 m` thick unreinforced
  limestone shaft wall has horizontal sliding `FoS = 0.74 < 1.0` (`FoS = 0.22` at `50 m` head,
  `p = 0.49 MPa`), and manual makeup-water lifting from the Nile burns **`22.8 TJ`** — *more*
  mechanical energy than dragging blocks up an `18.5M m³` full straight ramp (`22.5 TJ`).

---

## 2026-12-21 — Phase 2: 2D Micro-DES Spot-Checker (`SimPy` + `shapely`) & 100-Seed Monte Carlo Shocks

**Reproduction command:**
```bash
uv run pyramids audit
```

**Runtime:** **`0.48 s`** wall-clock for all 10 baselines × 5 sampled bottleneck courses (`[1, 50,
75, 130, 195]`, 50 2-day `SimPy` discrete-event runs with cached `shapely` swept-path polygons) +
1,000 Monte Carlo breakdown/drought shock trials.

### 1. Phase 2 Audit Results Across All 10 Baselines

| Plan | Physics | Base | P50 | P90 | P(On-Time) | DES Penalty | Deadlocks | Min Clear. | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `01-straight-ramp-full` | `HARD_FAIL` | 44.1 yr | 48.9 yr | 52.7 yr | 0% | 1.14× | 0 | +3.50 m | `ATTESTED` |
| `02-hybrid-external-ramp` | **`PASS`** | 18.8 yr | **27.5 yr** | **31.7 yr** | **37%** | **1.42×** | 0 | +0.48 m | `ATTESTED` |
| `03-hatnub-steep-ramp` | `HARD_FAIL` | 23.9 yr | 35.6 yr | 41.4 yr | 0% | 1.42× | 0 | +0.48 m | `ATTESTED` |
| `04-houdin-internal-spiral` | `HARD_FAIL` | 39.2 yr | 47.5 yr | 57.9 yr | 0% | 1.13× | 0 | +0.28 m | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | `HARD_FAIL` | 35.1 yr | 45.2 yr | 52.5 yr | 0% | 1.21× | 0 | +2.20 m | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | `HARD_FAIL` | 20.1 yr | 25.1 yr | 29.1 yr | 75% | 1.18× | 0 | +0.63 m | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | `HARD_FAIL` | **23.7 yr** | 27.1 yr | 31.6 yr | 48% | 1.07× | 0 | +2.50 m | `ATTESTED` |
| `08-water-lock-elevator` | `HARD_FAIL` | 60.1 yr | 70.1 yr | 81.5 yr | 0% | 1.10× | 0 | +5.00 m | `TENSIONED` |
| `09-green-sahara-elephants` | **`PASS`** | 25.8 yr | 30.7 yr | 34.8 yr | **100%** | 1.14× | 0 | +3.00 m | `TENSIONED` |
| `10-wildcard-novel-cradle` | **`PASS`** | 18.9 yr | **23.7 yr** | **27.3 yr** | **88%** | **1.19×** | 0 | +3.20 m | `NOVEL_COMPATIBLE` |

### 2. Three Sharp Engineering Discoveries from Phase 2
1. **Serial 90° corner queues separate tied deterministic plans (`37%` vs. `88%` on-time!):**
   In deterministic Phase 1, `02-hybrid-external-ramp` (`18.8 yr`) and `10-wildcard-novel-cradle`
   (`18.9 yr`) looked virtually identical. Under real 2D discrete-event queueing and operational
   shocks, the single serial corner turning pad on `02-hybrid-external-ramp`'s upper spiral ramp
   adds a **`1.42×` congestion penalty** (pushing P50 to `27.5 yr`, P90 to `31.7 yr` — only
   **`37%`** on-time within 27 yr). By contrast, `10-wildcard-novel-cradle` runs straight-line
   external timber tracks above `z = 65 m` with zero 90° turns (`1.19×` penalty → P50 `23.7 yr`,
   P90 `27.3 yr`, **`88%` on-time**).
2. **Parallel corner channels genuinely pay off (`06-rosell-roig-edge-ramp`):** Rosell Roig's
   4-channel helical IER drops corner congestion from `1.42×` down to `1.18×` (`P50 = 25.1 yr`,
   `75%` on-time) — confirming its bulk-throughput advantage while keeping its G5 heavy-lift gap
   visible.
3. **Honest multi-tier lever staffing closes the Phase 1 caveat (`07-herodotus-levers-only`):**
   Replacing naive 6-worker/10-min lever tiers with experimental archaeology bounds (`14` workers/
   tier, `30 min`/course-lift, `16 m` perimeter slot spacing) moves pure Herodotus levers from an
   artificial `4.1 yr` to a realistic **`23.7 yr` base / `27.1 yr` P50 / `31.6 yr` P90** (still
   `HARD_FAIL` on G4/G5 for 60 t granite beams).
- **Next major test (`Phase 3 / Engine 2`):** Coupling quarry-face concurrency (testing Dubray &
  Choi's 2026 quarry-bound finding), `labor_regime` + `shifts_per_day`, mortar kiln fuel
  (`~400–500 kt`), copper wear, seasonal Nile barges, and 365-day elephant/oxen upkeep.

---

## 2026-12-21 — Phase 3: Engine 2 Coupled Supply, Labor Regimes, Quarry Transition & 365-Day Fauna

**Reproduction commands:**
```bash
uv run pyramids coupled
uv run pyramids labor-compare
uv run pyramids eval plans/baselines/10-wildcard-novel-cradle.yaml --coupled --micro-des --shocks 100
```

**Runtime:** **`0.49 s`** wall-clock for all 10 baselines with full Engine 1 + Engine 2 (`G1–G7`)
+ 5-course 2D `SimPy`/`shapely` Micro-DES + 100-seed Monte Carlo shocks.

### 1. Resolving the Dubray & Choi (2026) vs. Rosell Roig (2025/2026) Bottleneck Tension
Running `uv run pyramids labor-compare` on `10-wildcard-novel-cradle` exposes a sharp **quarry
phase transition** controlled by the number of simultaneously active stepped quarry benches in
Khufu's Main Quarry (`~900 m` horseshoe perimeter):

| Configuration (`30k` cap, `27 yr` limit) | Verdict | Base | P90 | P(On-Time) | Quarry Rate | Binding Regime | Active Headcount (Support/Guards) |
|---|---|---:|---:|---:|---:|---|---:|
| **Single-bench quarry (Dubray test)** | `PASS` | 23.6 yr | 34.2 yr | **14%** | `331 m³/d` | **`QUARRY-BOUND`** | `3,586` (`740`) |
| **Coerced slaves (1 shift, 2 benches)** | `PASS` | 24.4 yr | 35.4 yr | **8%** | `488 m³/d` | `lift-bound` | `5,196` (`1,485`) |
| **Rotating corvée + pros (1 shift, 2 benches)** | `PASS` | 19.9 yr | 28.8 yr | **76%** | `512 m³/d` | `lift-bound` | `4,597` (`949`) |
| **Permanent pros (1 shift, 2 benches)** | `PASS` | 18.9 yr | 27.3 yr | **88%** | `518 m³/d` | `lift-bound` | `4,524` (`876`) |
| **Permanent pros (2 staggered shifts, 2 benches)** | `PASS` | **11.0 yr** | **15.6 yr** | **100%** | `1,037 m³/d` | `lift-bound` | `7,686` (`1,488`) |

- **Takeaway 1 (Quarry vs. Lift):** With **1 active quarry bench** (`331 m³/day`, closely matching
  Dubray & Choi's `283 m³/day`), the Giza Main Quarry starves the lifting system (`QUARRY-BOUND`,
  only `14%` P(on-time)). Stepping the quarry into **2+ concurrent benches** raises extraction to
  `512+ m³/day` (`13.9 yr` quarry time) and flips the pyramid back to **lift-bound**.
- **Takeaway 2 (Slaves vs. Professionals):** Purely through physics (`0.68×` sustained power,
  `12%` breakage/rework, `0.84×` breakdown availability, `22%` guard overhead), coerced slave labor
  collapses on-time probability from **`88%` → `8%`** while requiring **+70% more non-productive
  support/guard staff** (`1,485` vs. `876`). Conversely, running **2 staggered shifts** of
  professionals (dawn + late afternoon avoiding midday heat) cuts completion to **`11.0 yr` base /
  `15.6 yr` P90 (`100%` on-time)** with only `~7,700` active workers — consistent with Heit
  el-Ghurab's permanent artisan housing scale.
- **Takeaway 3 (365-Day Elephant Forage Trap):** `09-green-sahara-elephants` (`120` Atlas elephants
  + `200` oxen + `400` donkeys) demands **`10.3 kt/yr`** (`~28 t/day`) of year-round forage. That
  clears wet-savanna Green Sahara ceilings (`40 kt/yr`, `G7 PASS`) but **HARD-FAILS** arid
  4th-Dynasty Giza (`6.0 kt/yr` ceiling).
- **Takeaway 4 (Hidden Consumables):** Closing Engine 2 accounts for **`~318 kt`** of gypsum-lime
  mortar requiring **`22.9 kt`** of kiln fuel, plus **`~100+ tonnes`** of copper lost to granite
  and limestone abrasion — matching the copper contamination spikes measured in Giza harbor cores.

---

## 2026-12-21 — Phase 4: Steelmanned 16-Plan Matrix, Shadow Prices & 2,000-Point Pareto Sweep

**Reproduction commands:**
```bash
uv run pyramids phase4
uv run pyramids eval plans/baselines/10-wildcard-novel-cradle.yaml --coupled --micro-des --shocks 100 --shadow-prices
```

Full committed matrix and JSON frontiers live in
[reports/phase4-baseline-matrix.md](../reports/phase4-baseline-matrix.md) and
[reports/phase4-pareto-frontiers.json](../reports/phase4-pareto-frontiers.json).

### 1. Compute Benchmark Check
- **2,000-point coupled 4D Pareto sweep** (`workforce × shift_hours × working_days × quarry_benches`
  on `10-wildcard-novel-cradle`): completed in **`1.11 s`** single-threaded (`0.56 ms/point`),
  confirming **1,133 / 2,000 (`56.7%`)** feasible points with fastest build **`13.0 yr`**.

### 2. What Steelmanning Revealed Across 16 Baselines
- **Steelmanned Counterweight & Internal Spiral Top the Bronze-Age Physics Leaderboard:**
  - `05b-scheuring-steelman-4track` (4 parallel sliding counterweight tracks + rotating wooden
    sheaves + 2 staggered professional shifts): **`13.5 yr` base / `19.1 yr` P90 (`100%` on-time,
    `100%` 3×3 T3 survival, `0.01M m³` fill, `2.7 TJ`)** — `NOVEL_COMPATIBLE`.
  - `04b-houdin-steelman-2shift` (43 m external ramp + 2-lane bypass internal spiral + 2 shifts +
    Grand Gallery counterweight): rescues Houdin from `41.7 yr` (`0%`) to **`12.6 yr` base /
    `24.1 yr` P90 (`99%` on-time, `0.37M m³` fill)** — `NOVEL_COMPATIBLE`.
  - `06b-rosell-roig-steelman` (4-channel IER + Grand Gallery granite counterweight): rescues IER
    from G5 failure to **`20.7 yr` base / `30.1 yr` P90 (`65%` on-time, `0.00M m³` fill)** —
    `NOVEL_COMPATIBLE`.
  - `03b-hatnub-plus-counterweight` (20% Hatnub steep bollard ramp + counterweight): cuts lower
    ramp fill in half vs. `02-hybrid-external-ramp` (`0.35M m³` vs. `0.75M m³`), and our 2D
    Micro-DES immediately caught a serial corner deadlock when 2 spiral lanes fed 1 corner pad.
- **Worldview W3 & W4 Boundary Insights:**
  - `11-w3-ancient-high-tech-hybrid` (80 t mechanized gantry cranes on 4 faces) passes all physics
    gates at **`7.7 yr` base / `11.0 yr` P90 (`100%` on-time, `2.3 TJ`)**, yet its top shadow-price
    lever is **`quarry_benches_plus1 (-1.38 yr)`** — proving mechanized lifting still hits quarry
    extraction walls unless quarrying is also accelerated (`TENSIONED` against Bronze-Age workshop
    traces).
  - `12-w4-cast-geopolymer-core` hits a fast `14.8 yr` stacking cadence, yet **HARD-FAILS Gate G7
    on CaO lime-calcination kiln fuel (`> 65 kt` arid ceiling)** alongside petrographic tensions.
- **Next up (`Phase 5`):** Dual-Mode Pharaoh Agent Benchmark (Mode A blind discovery +
  `NovelAssumption` + Tightening Ratchet, and Mode B Fixed Worldviews + Wildcard W6).

---

## 2026-12-21 — Phase 5: Dual-Mode Pharaoh Agent Benchmark & Tightening Ratchet

**Reproduction commands:**
```bash
uv run python scripts/archive_phase5_runs.py
uv run pyramids phase5
uv run pyramids ratchet plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml
uv run pyramids ratchet plans/agent-runs/2026-12-21-w6-wildcard-hydro-roll-tower/plan.yaml
uv run pyramids ratchet plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml
uv run pytest -v
```

Three independent Pharaoh agents were run under distinct information barriers and worldview locks,
and every submission was archived under `plans/agent-runs/` and verified deterministically through
Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES, 100-seed Monte Carlo shocks,
3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet (see full leaderboard in
`reports/phase5-agent-leaderboard.md`).

### 1. Three-Way Pareto Frontier Across Live Pharaoh Agents

| Agent Run | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Peak Workers | Ratchet Survival | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **Agent #1 (Blind Mode A)** `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PASS** (N/A) | `14.2 yr` | `18.4 / 21.1 yr` | `100%` | `67%` | `0.28M m³` | `3.6 TJ` | `12,342` | 6/7 (breaks only on `1 shift`) | `NOVEL_COMPATIBLE` |
| **Agent #2 (Wildcard W6)** `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PASS** (PASS) | `13.1 yr` | `16.4 / 19.8 yr` | `100%` | `67%` | **`0.02M m³`** | **`2.8 TJ`** | **`8,390`** | 6/7 (survives losing wet climate & oxen; slow on `1 shift`) | `TENSIONED` |
| **Agent #3 (Strict W1a, Iter 2)** `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PASS** (PASS) | **`10.9 yr`** | **`14.3 / 16.0 yr`** | `100%` | `67%` | `1.51M m³` | `5.8 TJ` | `10,139` | **7/7 bulletproof** (`1 shift` = `89%`, `1 bench` = `100%`, `slaves` = `100%`) | `ATTESTED` |

### 2. Key Engineering & Epistemic Discoveries

1. **Blind discovery converges on universal physical walls (Agent #1):**
   - With `docs/theories.md`, `docs/prior-art.md`, and `plans/baselines/` withheld, Blind Agent #1
     independently derived from pure geometry and mechanics: (a) capping the external South ramp at
     `z = 43.0 m` (`Course 50`, `64.7%` of volume, `537.5 m` run) to respect the `750 m` South
     plateau limit and wall-height stability, (b) eliminating all 90-degree turns for the 43
     granite beams via a recessed straight South core stone spine (`17%` grade + `45 t` ballast +
     sand-box lowering), (c) hoisting Courses 51–175 via mid-face **Living-Weight Balanced Flank
     Funiculars** (45 workers climbing stairs to ballast descending carriages over rotating hardwood
     sheaves, keeping all 4 corners exposed), and (d) restricting cedar lever tiers to the top
     `0.26%` apex (`Courses 176–210`).
   - Result: `100%` on-time (`P90 = 21.1 yr`), `0.28M m³` fill, `3.6 TJ`, `NOVEL_COMPATIBLE`,
     surviving arid/seasonal Nile (`99%`) and a 1-bench quarry (`100%`), requiring only rotating
     sheaves and 2 shifts.
2. **Closed-loop shadow-price optimization rescues strict mainstream `W1a` — at a steep earthworks price (Agent #3 Iter 1 → Iter 2):**
   - In **Iteration 1**, Agent #3's strict `W1a` plan (`2` up-lanes on Courses 1–98, `1` up-lane on
     single-face South zigzag) passed all 7 gates (`ATTESTED`, `WV=PASS`) but ran too slowly
     (`26.0 yr` base, `39.3 yr` P90, `8%` on-time, `33%` T3 survival).
   - Guided by the deterministic shadow-price report, **Iteration 2** widened the lower `8.5%`
     straight ramp to `5 up / 3 down` (`36 m` wide), extended the Khufu-dated `12.5%` Hatnub ramp
     to `Course 104` (`z = 80.9 m`, `5 up / 2 down`, `30 m` wide, `634 m` run — `116 m` inside the
     South plateau limit), split the upper zigzag (`Courses 105–185`) onto two independent faces
     (`south`, `east`, `11 m` turn pads, keeping North & West corners open for surveying), and
     tuned `2` staggered `8.5 h` shifts × `330 d/yr`.
   - Result: jumped from `8%` to **`100%` on-time** (`10.9 yr` base, `16.0 yr` P90) and survived
     **every** tightening-ratchet probe (`89%` on-time even on a single shift; `100%` under a
     1-bench quarry or coerced labor) with zero unattested tools. **However**, it buys that speed
     with **`1.51M m³` of temporary ramp fill** (`71%` of net pyramid masonry; `0.99M m³` net spoil
     after `35%` recycling — `58%` of Giza's `1.7M m³` spoil sink) and **`5.8 TJ`** of mechanical
     work.
3. **Tightening Ratchet separates load-bearing physics from cosmetic assumptions (Agent #2 Wildcard W6):**
   - Agent #2 combined a `6500 BCE` Green-Sahara `+48 m` escarpment gravity aqueduct powering
     octagonal cedar rolling-drum cradles (`Courses 1–50`) with external climbing counterweight
     hoist-towers on `51.84°` captive acacia-roller face skidways (`Courses 51–165` + all 43
     granite beams) and summit shadoof-derricks (`Courses 166–210`).
   - It reached the lowest physical footprint of any tested plan: **`0.02M m³` temporary fill**
     (75× smaller than Strict W1a), **`2.8 TJ` mechanical energy** (just `2%` above the `2.74 TJ`
     datum-split gravity floor), and **`8,390` peak workers** (`100%` on-time, `P90 = 19.8 yr`).
   - Crucially, the **Tightening Ratchet** revealed that stripping away its Green Sahara climate,
     gravity aqueduct, and 120 oxen (`arid + seasonal Nile`, `zero oxen`) leaves the plan at
     **`99–100%` on-time**! The load-bearing physics wasn't the `TENSIONED` wet-epoch dating; it
     was low-friction rolling cradles plus external counterweight hoisting.
4. **Independent multi-face switchback capacity fix in `spot_checker.py`:**
   - Updated `src/pyramids/micro_des/spot_checker.py` so `EdgeType.ZIGZAG_RAMP` scales switchback
     pad capacity by `n_faces` (matching `EdgeType.INTEGRATED_EDGE_RAMP`), since independent
     single-face switchback ramps on separate faces (`south` and `east`) do not share a serial
     wrap-around corner pad.
5. **Verification:** `ruff format`, `ruff check`, strict `mypy` (22 source files), and `pytest`
   (17/17 tests across Phases 0–5, `1.28 s`) all pass cleanly.
- **Next up (`Phase 6`):** Cross-Site Validation — plug in Djoser, Meidum, Bent, Red, Khafre,
  Menkaure, and non-Egyptian megalithic stress-test sites (Baalbek, Puma Punku, Sacsayhuamán)
  without modifying the core physics engine.

---

## 2026-12-21 — Hard Realism Stress Pack (Engine 1 + Engine 2.1 + Desert Shocks)

**Reproduction commands:**
```bash
uv run python scripts/archive_phase5_runs.py
uv run pyramids phase4
uv run pyramids coupled
uv run pytest -v
```

Prompted by a critical audit of why all three Phase 5 Pharaoh agents initially hit `100%` on-time,
six physically grounded constraints were added to `gates.py`, `supply.py`, `simulator.py`, and
`stochastic.py` (documented in `docs/physical-model.md`):
1. **Diminishing returns on a 2nd shift (`gates.py`):** Without artificial lighting, a 2nd shift
   faces midday desert heat / twilight and shift-changeover friction (`1.50×` net daily throughput
   vs. `1` shift, down from `1.88×`).
2. **Non-alloy friction floor & novel-rig wear availability (`gates.py`):** Dusty wooden rollers
   and sheaves cannot sustain $\mu_k < 0.055$ without hardened metal bearings; unproven `NOVEL_EDGE`
   timber rigs are capped at `0.78` availability.
3. **Phase-transition downtime & precision Tura casing finishing (`gates.py`):** Architectural phase
   changes pay `0.35–0.60 yr` of ramp junction re-grading / hoist-tower relocation downtime, plus a
   realistic top-down optical casing dressing tail (`~320 d` scaled by labor regime).
4. **Aswan granite critical-path deadline (`supply.py` Gate `G7`):** Stocks (2003) cutting/pounding
   rates (`9 cm³/hr` copper+sand saw, `12 cm³/hr` dolerite pounding) are staffed with up to `450`
   granite specialists (counted in headcount & rations) and must finish before Course 50 (`z ≈ 43 m`,
   2-year head start). Under pessimistic `low` Stocks rates (`3 cm³/hr`), Aswan granite prep stalls
   the King's Chamber by `> 2 yr`!
5. **Annual Sinai copper smelting & Byblos structural timber ceilings (`supply.py` Gate `G7`):**
   Irrecoverable abrasive copper wear is capped at `8.5 t/yr` for Bronze-Age mining (`50 t/yr` for
   hardened alloys); structural cedar/acacia timber (deduplicated by unique rig-face installation +
   `25%` vertical extension wear) is capped at `35,000 m³` in arid Egypt (`120,000 m³` Green Sahara).
6. **Harsher desert reality (`stochastic.py`):** Added arid *khamsin* sandstorm/heat drag (`+3–9%`)
   and an `18%` tail probability (`8%` Green Sahara) of a `1.5–3.5 yr` multi-year Nile failure /
   famine / redesign crisis.

### Impact on the "100% On-Time" Pharaoh Agents & 2,000-Point Sweep

| Target | Before Hard Realism | After Hard Realism | Governing Change |
|---|---|---|---|
| **Agent #1 (Blind Mode A — Flank Funiculars)** | `14.2 yr` · `P90=21.1 yr` · **`100%` on-time** | `20.2 yr` · `P90=31.9 yr` · **`12%` on-time** | `0.78` rig availability + phase transitions + *khamsin*/famine shocks crushed schedule margin; `32,390 m³` timber barely clears `35,000 m³` cap |
| **Agent #2 (Wildcard W6 — Hydro-Roll & Towers)** | `13.1 yr` · `P90=19.8 yr` · **`100%` on-time** | `19.9 yr` · `P90=30.4 yr` · **`45%` on-time** | Drops below a coin flip; `0.055` wood-friction floor + tower relocation downtime + desert shocks hit hard |
| **Agent #3 (Strict W1a, Iter 2 — 36m/30m Ramp)** | `10.9 yr` · `P90=16.0 yr` · **`100%` on-time** (`1 shift=89%`) | `13.8 yr` · **`P50=19.4 / P90=22.2 yr`** · **`100%` on-time** (`1 shift=58%`) | Still passes, now matching Khufu's real `~20–27 yr` window; #1 upstream constraint becomes **Sinai copper smelting (`7.43 / 8.5 t/yr`)** |
| **2,000-pt 4D Coupled Pareto Sweep** | Fastest `10.9 yr` | **`886 / 2,000` feasible (`44.3%`)**, fastest **`14.1 yr`** | Over half the parameter space eliminated (`1.15 s` runtime) |

- **Verification:** `ruff format`, `ruff check`, strict `mypy` (22 files), and `pytest` (`18/18`
  tests passing in `1.36 s`, including `test_hard_realism_stress_pack_mechanisms`).

---

## 2026-12-21 — Phase 5 Round 2: Hard Realism Comeback (Blind Agent #1 & Wildcard Agent #2)

**Reproduction commands:**
```bash
uv run python scripts/archive_phase5_runs.py
uv run pyramids phase5
uv run pytest -v
```

Given only their deterministic Hard Realism reports and shadow prices (preserving Blind Agent #1's
information barrier from `docs/theories.md` and `plans/baselines/`), both agents redesigned their
architectures for Round 2 and converged on a remarkably tight **`13.1–13.8 yr` base / `19.4–21.4 yr`
P50 / `22.2–24.7 yr` P90** three-way Pareto frontier:

| Agent Run | Round 1 (Hard Realism) | Round 2 Comeback | Temp Fill | Energy | Workers | Key Comeback Breakthrough |
|---|---|---|---|---|---|---|
| **Agent #1 (Blind Mode A, `v2b`)** | `20.2 yr` · `P90=31.9` · **`12%`** | `13.2 yr` · `P90=23.2` · **`98%`** | `0.30M m³` | `3.5 TJ` | `13,670` | Merged 4→3 phases (`Courses 51–180` on 3 faces `E/W/N`, eliminating transition stall & timber extension surcharge), switched to strict arid seasonal Nile (`khufu_branch_seasonal`), and paced to `300 d/yr` + `4-up/2-down` ramp after `v2` (`11.6 yr`) ran *too fast* for Sinai copper (`8.9 > 8.5 t/yr`)! |
| **Agent #2 (Wildcard W6, `v2`)** | `19.9 yr` · `P90=30.4` · **`45%`** | `13.1 yr` · `P90=24.7` · **`90%`** | **`0.01M m³`** | **`2.8 TJ`** | **`5,885`** | Switched to **native single daylight shift** (`shifts_per_day = 1`, `10.0 h × 305 d/yr`), replaced wet-climate aqueduct with `100% human_reset_paid` across all phases (survives `arid + seasonal Nile` at `77%` on-time!), merged Phases 2–3 into one continuous `51–180` climbing counterweight phase (`mu_k = 0.058`, `avail = 0.78`). |
| **Agent #3 (Strict W1a, `v2`)** | `13.8 yr` · `P90=22.2` · **`100%`** | `13.8 yr` · `P90=22.2` · **`100%`** | `1.51M m³` | `5.8 TJ` | `10,357` | Unchanged champion on T3 survival (`67%`), `ATTESTED` concordance, and `7/7` ratchet survival — at the price of `1.51M m³` temporary ramp fill (5× Agent #1, 150× Agent #2). |

### Notable Emergent Insight: The "Copper Speed Limit"
In Round 2a, Blind Agent #1's `5-up/3-down` ramp + `8-track` flank funiculars completed Khufu in
`11.6 yr` base (`100%` on-time, `0` deadlocks, `24.9k m³` timber) — yet **HARD-FAILED Gate G7**
because burning `103.9 t` of irrecoverable abrasive copper dust in `11.6 yr` demanded **`8.9 t/yr`**,
exceeding Bronze-Age Sinai smelting capacity (`8.5 t/yr`). Throttling slightly to `4-up/2-down` and
`300 d/yr` (`v2b`) intentionally paced base duration to `13.2 yr`, clearing the copper speed limit
while cutting ramp fill to `0.30M m³` and holding **`98%` on-time**.

- **Verification:** `ruff check`, strict `mypy` (22 files), and `pytest` (`18/18` passing in `1.41 s`).
- **Next up (`Phase 6`):** Cross-Site Validation (Djoser, Meidum, Bent, Red, Khafre, Menkaure, plus
  Baalbek / Puma Punku / Sacsayhuamán).

---

## 2026-12-21 — Simulator v2 Overhaul (3-Agent Red-Team Audit & Loophole Closure)

**Reproduction commands:**
```bash
uv run pyramids phase4
uv run python scripts/archive_phase5_runs.py
uv run pyramids phase5
uv run pytest -v
```

Before Phase 6, three independent adversarial reviewer subagents (**Structural & Materials**,
**Logistics & Operations**, and **Benchmark & Loophole Auditor**) audited the simulator line by
line and uncovered major structural/materials gaps, missing logistics work, and live-verified code
bugs. Every P0/P1 finding was fixed in **Simulator v2**:

1. **Real geotechnical gravity-wall equilibrium (`G3`, `closed_form.py`, `gates.py`):** Replaced
   `wall_cap_pa / p_a` with sliding + overturning + fractured rock-mass toe-bearing equilibrium
   (`~8.25 MPa`). Dressed-stone gravity walls (`B ≈ 0.48 H` up to `26 m`) now pass up to `z ≈ 55 m`
   (while charging their quarried masonry volume to `Engine 2`) and **collapse above ~60 m** (killing
   71–81 m skyscraper embankments). Added `ZIGZAG_RAMP` hairpin room (`side - 2*turn_pad >= 12 m`)
   and multi-face `G1`/`G2` cliff checks.
2. **Real rigging, perpendicular wood bearing & masonry anchor pullout (`G4`, `primitives.yaml`):**
   Added plant-fiber rope derating (splice/bend/wear/uneven load sharing) + rope self-weight,
   `acacia_perp_bearing_mpa` (`11.5 MPa`) Hertzian roller-contact checks, steep headframe anchor
   pullout checks, granite flexural checks, and wired all previously dead `NovelAssumptionParams`
   (`max_payload_kg`, `breakaway_friction_mu_s`, `energy_reset_mode`, kinematic `cycle_time_s`
   floor, physics-bounded `mechanical_efficiency`).
3. **Full logistics & consumables closure (`G6`, `G7`, `supply.py`):** Included quarry-to-base drag
   (`+4.5 TJ`), horizontal deck dragging, ramp retaining-wall masonry & earthworks labor, Little's
   Law stair-climbing ballast crews, true 2-shift stacking headcount, camp baking/cooking + copper
   re-forging charcoal fuel, uphill tafla wetting water + water carriers, plant-fiber rope wear,
   and simultaneous *Akhet* harbor cargo. Replaced `copper_loss / years <= 8.5` with a stockpile +
   annual smelting budget (`35 t + 8.5 t/yr × (T + 2 yr)`) to remove the perverse slowdown incentive.
4. **Epistemic, Micro-DES & Phase 6 bug fixes (`schemas.py`, `sensitivity.py`, `spot_checker.py`,
   `simulator.py`, `stochastic.py`, `harness.py`):**
   - Added `adverse_direction` to every `BoundedValue` so `"pessimistic"` tests true worst-case loads
     and worst-case resistances simultaneously (fixing the T3 polarity inversion bug).
   - Fixed `LEVER_TIER` in `G5`, unbundled `transition_years` from `0.65 * temp_fin_years`, fixed
     Micro-DES supercritical arrival rate ($\rho > 1$), added correlated Nile-flood & monolith-drop
     shocks, and enforced **all 13 axes + EdgeType tech tiers** in `_check_worldview_compliance()`.
   - De-hardcoded Khufu assumptions (empty `site.megaliths` safe, granite volume/deadline & casing
     dressing & Micro-DES quantiles derived from `SiteDossier`).

### Simulator v2 Shakeout Results
- **Surviving baselines (4 of 16, see `reports/phase4-baseline-matrix.md`):**
  - `02-hybrid-external-ramp` (`ATTESTED`, `49.6 m` dressed-stone lower ramp + spiral): `21.8 yr` base, `44%` on-time (`67%` T3 survival).
  - `04b-houdin-steelman-2shift` (`NOVEL_COMPATIBLE`, `49.6 m` dressed-stone lower ramp + internal spiral): **`16.8 yr` base, `P90 = 25.6 yr`, `95%` on-time** (`67%` T3 survival, `13,217` workers).
  - `06b-rosell-roig-steelman` (`NOVEL_COMPATIBLE`, 4-channel integrated edge-ramp + Grand Gallery CW): **`21.0 yr` base, `P90 = 28.4 yr`, `75%` on-time** (`0.01M m³` fill, `6,869` workers, `67%` T3 survival).
  - `11-w3-ancient-high-tech-hybrid` (`TENSIONED`): `10.1 yr` base, `99%` on-time (`67%` T3 survival).
- **All 3 archived Phase 5 Pharaoh Agents exposed (`reports/phase5-agent-leaderboard.md`):**
  - **Agent #1 (`v2b`):** `G3` passed (`43 m` wall sound!), `98%` on-time (`14.8 yr`), but caught on its own `max_payload_kg` (`2,500 < 3,327 kg`) and `35,780 m³ > 35,000 m³` timber (`18,916` true workers, `9.3 TJ`).
  - **Agent #2 (`v2`):** Caught on `max_payload_kg` (`4,000 < 6,340 kg`), acacia roller perpendicular crushing (`23.4 > 11.5 MPa`), steep masonry anchor pullout (`500 > 367 kN`), and kinematic flank cycle time (`25.2 yr`, `18%` on-time, `13.4 TJ` true energy).
  - **Agent #3 (`v2`):** Caught on 13-axis `WORLDVIEW_FAIL` (snuck `2 shifts`, `330 d/yr`, `3 benches`, `permanent_professionals` into `W1a`), `G2` Course 185 zigzag hairpin collapse (`4.9 m` straight run), and `G3` `80.9 m` retaining wall collapse (`FoS = 0.76`).
- **Verification:** `ruff check`, strict `mypy` (22 files), and `pytest` (`22/22` tests passing in
  `1.41 s`, including `tests/test_v2_redteam_physics.py`).

---

## 2026-12-21 — Phase 6: Cross-Site Validation (10 Monuments, Zero Engine Edits)

**Reproduction commands:**
```bash
uv run python scripts/generate_cross_site_dossiers.py
uv run pyramids phase6
uv run pytest -v
```

Nine new monumental dossiers were generated under `evidence/sites/<site_id>/` (bringing the suite
to **10 monuments**: 7 Egyptian pyramids spanning the 3rd–4th Dynasties plus 3 non-Egyptian
megalithic stress tests) and evaluated through **Simulator v2** across 4 standardized site-adaptive
archetypes (`A_attested_ramp`, `B_houdin_2shift`, `C_rosell_roig_ier`, `D_iron_capstan`) with
**zero changes to the core physics engine** (full table in `reports/phase6-cross-site-matrix.md`):

### 1. Emergent Cross-Site Physical Insights

1. **Early Egyptian Pyramids (`Djoser`, `Meidum`, `Bent`, `Red`) close cleanly on simple Bronze-Age ramps:**
   - All four monuments (`275k–1,694k m³`, zero Aswan granite ceiling beams) **PASS** under pure
     `A_attested_ramp` (`<= 48 m` dressed-stone straight ramp + clinging spiral, `1 shift`, `300 d/yr`)
     at `9.2–18.8 yr` base (`94–100%` on-time, `2,962–5,639` total workers), requiring zero
     counterweights or internal ramps.
2. **Menkaure's & Khafre's Granite Casing Mystery Emerges Directly From Stocks's Cutting Rates:**
   - Despite Menkaure being **11× smaller than Khufu** (`233k m³` vs. `2.59M m³`), every Bronze-Age
     archetype **HARD-FAILS Gate G7** on Menkaure (`37.3 yr` granite prep, `35.0 yr` critical-path
     stall!) because encasing **16 lower courses** in Aswan granite starting at Course 2 creates
     vastly more granite surface area than Khufu's King's Chamber.
   - This independently reproduces the exact archaeological signature observed on the plateau today:
     Menkaure **abandoned granite casing after Course 16** (switching back to soft Tura limestone)
     and **left most of the granite casing blocks rough and undressed with quarry bosses intact**!
     Khafre shows the same early-course granite squeeze (`15.3 yr` prep if fully pre-dressed before
     Course 2), explaining why Khafre stopped granite casing after 1–2 courses.
3. **Baalbek's 800-Tonne Trilithon Cleanly Separates Bronze-Age Rigging From Roman Iron Capstans:**
   - Every Bronze-Age archetype (`A`, `B`, `C`) **HARD-FAILS G4 & G5** on Baalbek's 800 t Trilithon
     (`3,030 kN` tension; derated 20-rope plant-fiber **`FoS = 0.46 < 1.50`**).
   - Roman compound iron-pulley capstans (`D_iron_capstan`, 48 heavy hawsers, stone-paved track)
     **PASS cleanly in `1.1 yr` (`100%` on-time, `2,157` workers)** — matching Adam (1977).
4. **Andean Megaliths (`Puma Punku` 131 t & `Sacsayhuamán` 125–200 t) Prove Wide Gentle Causeways:**
   - Bronze-Age `A_attested_ramp` fails **only `G5`** on a `12 m` / `8.5%` ramp (`892` burst haulers
     needed vs. `532` fitting in `12 m`), physically proving that pre-wheel Andean builders required
     **wide, gently graded overland drag causeways (`20–30 m` wide, `< 4%` grade)** with fanned-out
     human haul teams — matching Protzen's (1993) field evidence and chronicler accounts.
5. **Parallelism vs. Raw Power on Khufu:**
   - The 2-face mechanized gantry (`D_iron_capstan`) passes all 9 smaller monuments (`0.8–25.4 yr`),
     yet **FAILS Khufu (`28.2 > 27.0 yr`)** because 2 tracks cannot match multi-lane/4-face
     parallelism across `2.59M m³` of bulk core stone!
- **Verification:** `ruff check`, strict `mypy` (23 source files), and `pytest` (`26/26` tests
  passing in `2.93 s`, including `tests/test_phase6_cross_site.py`).

---

## 2026-12-21 — Round 3 Pharaoh Agent Comeback on Simulator v2 (All 3 Pass Red-Teamed Physics!)

**Reproduction commands:**
```bash
uv run python scripts/archive_phase5_runs.py
uv run pyramids phase5
uv run pytest -v
```

Confronted with Simulator v2's full red-teamed physics (Rankine gravity-wall equilibrium, rope
derating + self-weight, perpendicular wood bearing, steep masonry anchor pullout, kinematic cycle
floors, full macro-logistics & camp/forging biomass fuel, true adverse 3×3 T3 polarity, and strict
13-axis worldview compliance), **all three Pharaoh Agents successfully redesigned their plans and
PASSED `G1–G7` with zero Micro-DES deadlocks and `67%` true adverse 3×3 T3 survival** (see
`reports/phase5-agent-leaderboard.md`):

| Agent (Round 3 `v3`) | Mode / WV | W1a Slack # | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | True Energy | True Workers | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Agent #3 (Strict W1a `v3`)** | `W1a` (**PASS**) | **`0`** | `22.4 yr` | **`26.5` / `29.3 yr`** | `60%` | `67%` | `0.84M m³` | `10.6 TJ` | **`8,889`** | **`ATTESTED`** |
| **Agent #1 (Blind Mode A `v3`)** | `open` | `6` | **`16.1 yr`** | `19.4 / 21.6 yr` | **`98%`** | `67%` | `0.46M m³` | **`9.3 TJ`** | `20,018` | **`NOVEL_COMPATIBLE`** |
| **Agent #2 (Wildcard W6 `v3`)** | `W6` (**PASS**) | `11` | `17.0 yr` | **`19.1 / 21.1 yr`** | **`98%`** | `67%` | **`0.05M m³`** | `13.6 TJ` | `16,204` | **`TENSIONED`** |

### Key Takeaways from the Round 3 Simulator v2 Comeback
1. **A 100% genuine 13-axis Strict `W1a` design (`Slack # = 0`) STILL closes Khufu — right on the Year 27 edge!**
   - Using strictly `1` daylight shift (`8.5 h × 300 d/yr`), `2` quarry benches, `rotating_corvee_plus_pros`
     (slashing camp cooking fuel by `45%` to clear arid Egypt's `140 kt` biomass cap), zero rotating
     sheaves, and zero novel assumptions, Agent #3 `v3` capped its freestanding dressed-stone `12%`
     Hatnub ramp at **`z = 51.5 m`** (`Course 61`, Rankine-safe!) and switched to 4-face → 2-face
     independent clinging zigzags (`4.5 m` inset pads, `20.2 m >> 12 m` straight run at Course 182)
     + 4-face apex levers.
   - It halved its ramp fill (`1.51M -> 0.84M m³`), required only **`8,889` workers**, and landed at
     **`P50 = 26.5 yr`** (`60%` on-time within `27 yr`) — mirroring Khufu's historical Year 27
     completion while showing there is almost zero margin left for coerced labor or a 1-bench quarry.
2. **Blind Agent #1 `v3` achieves the lowest mechanical energy (`9.3 TJ`) & `98%` on-time (`NOVEL_COMPATIBLE`):**
   - Raised `max_payload_kg: 3,600 kg`, ended Phase 2 at Course 170 (`z = 123 m`) for anchor safety,
     and trimmed Phase 2 to `6` ground-fed E/W/N flank funicular tracks (`~28k m³ << 35k m³` timber),
     surviving `arid + seasonal Nile`, `300 d/yr × 8.5 h`, and `1 quarry bench` at **`98%` on-time**.
3. **Wildcard Agent #2 `v3` solves wood-roller crushing & anchor pullout with `0.05M m³` fill (`98%` on-time):**
   - Replaced narrow wood rollers under `60–72 t` granite with wide flat twin-runner cedar sledges
     (`0.11 MPa << 11.5 MPa`) and pulled its steep hoists into `36.5°` (`grade = 0.74 < 0.80`)
     zippered core-trough chases with bedrock counterweight drop-pits (hitting the fastest `P90 = 21.1 yr`
     at 17× less temporary fill than Strict `W1a`). Also fixed a false-positive `"roller"` substring
     match on `"zero cylindrical rollers"` in `gates.py`.
- **Verification:** `ruff check`, strict `mypy` (23 source files), and `pytest` (`26/26` passing).

## 2026-12-21 — Engine Constant Sensitivity Audit (Simulator v3.2, `e02a15b`)

- **Question:** Do the Khufu PASS / HARD_FAIL verdicts follow from sourced physics, or from unsourced
  numeric literals inside `gates.py` and `supply.py`?
- **Scenario:** all 29 `giza-khufu` plans (baselines, wildcards, agent runs); `supply_mode=coupled`,
  no Micro-DES, no shocks, `G8` off; clean checkout of `e02a15b` (uncommitted `v3.3` edits excluded).
- **Parameter vector:** each of 694 literals scaled one at a time by `x0.9 / x1.1` and `x0.75 / x1.25`;
  then 31 contested groups jointly by independent `U[0.75, 1.25]`, 400 draws, seed `20261221`.
- **Reproduce:** `uv run python scripts/constant_sensitivity_audit.py` (`--factors 0.9 1.1 --out
  reports/constant-sensitivity-audit-10pct`; `--joint 400`).

| Result | Value |
|---|---|
| Non-identity literals flipping ≥ 1 verdict (`±10%` / `±25%`) | 21 / 56, of which 0 / 4 have a nearby citation |
| Literals with no effect on any Khufu plan at `±25%` | 459 of 694 |
| Joint pass fraction, baseline-PASS plans | 14% (Rosell Roig IER, hybrid external ramp) – 66% (W3 high-tech hybrid); Strict W1a 61%, Houdin 2-shift 27% |
| Joint pass fraction, baseline-FAIL plans | 0% for 16 of 18; 3% and 2% for the other two |
| Largest single-literal duration effect | `earthwork_rate_loose = 1200 m³/d` (`gates.py:2166`): `27.3 yr` at `x0.75` |
| Strict W1a headcount, `support_ratio` 0.16 → 0.28 | 14,404 → 15,639 (v3.1: 13,451; v2: 8,889) |

**What this changes:** (1) PASS verdicts are knife-edge outcomes of plans optimized against the
current constants. They should be reported as pass fractions, and the three classic Khufu families
cannot be ranked by this simulator until the constants are sourced. (2) The `v3.2` casualty-log
failures are robust to constant magnitudes (they fail on 4–5 gates at once). (3) The Heit el-Ghurab
headcount agreement is a calibration outcome, not validation. (4) Finding 2's quarry-bound
vs. lift-bound switch depends on two unsourced quarry constants (`1.05` quarrymen per metre of face,
`0.55` per extra bench). Full list, reasoning and recommended fixes:
[contested-constants.md](contested-constants.md).

## 2026-12-21 — Rule-Ablation Audit, v3.3 Constant Re-run & IER Grade Invariance (`cadedb2`)

- **Question:** Do the categorical rules (not just their thresholds) decide Khufu verdicts
  asymmetrically, and does the v3.3 engine change the constant-sensitivity picture?
- **Scenario:** all 31 `giza-khufu` plans; `supply_mode=coupled`, no Micro-DES, no shocks, `G8` off;
  clean checkout of `cadedb2`.
- **Reproduce:** `uv run python scripts/rule_ablation_audit.py`;
  `uv run python scripts/constant_sensitivity_audit.py --joint 400`.

| Result | Value |
|---|---|
| Rule sites (`*_violations.append`) in `gates.py` + `supply.py` | 95 (83 categorical, 12 budget); 1 with a nearby citation |
| Rule-site count across engine commits | monotone `32 → 95`, never reduced |
| Categorical blocker pairs from the 9 `v3.2` rules | ATTESTED 1 / 14, NOVEL_COMPATIBLE 16 / 23, TENSIONED 3 / 9 |
| Plans PASS in `v3.1`, HARD_FAIL in `v3.2` | 6; for 5 of them every categorical blocker is a `v3.2` rule |
| Failing plans blocked by budgets only | `03b-hatnub-plus-counterweight`, `05b-scheuring-steelman-4track` |
| Joint `±25%` pass fractions, 29 pre-existing plans | identical to v3.2 |
| `wildcard-stealth-v33-honest-v1` joint pass fraction | 8% (most fragile PASS) |
| `06b-rosell-roig-steelman` bulk stacking vs. IER grade `4°–10°` | constant `19.77 yr`; total `15.5 → 26.7 yr` for IER headway `200 → 360 s` |

**What this changes:** (1) The `v3.2` casualty-log failures rest on 9 uncited rules added in one AI
review pass that was triggered by unconventional plans passing; they are not independent
corroboration even though they span 4–5 gates. Those 9 rules are the first candidates for human
expert review. (2) `HARD_FAIL` mixes "physically blocked" with "too slow / over budget"; two plans are
the latter only. (3) The un-tuned Rosell Roig timeline agreement in
`docs/external-validation-and-citations.md` restates the hardcoded IER headway; IER grade does not
affect throughput. (4) `docs/methodology.md` rule 5 (treat surprising Wildcard passes as bugs) was
made symmetric and a rule 6 (symmetric auditing) added.

## 2026-12-21 — v4.0 Commit A: Contested Constants Moved to `evidence/engine-constants.yaml` (No Behaviour Change)

- **Change:** 27 uncited engine constants (26 audit groups + the unredirected rope bend factor)
  moved from literals in `gates.py` / `supply.py` into `evidence/engine-constants.yaml`
  (`PrimitiveSet.engine`, tier `T4`, `source_id: unsourced_engine_judgement_v3`, placeholder `±25%`
  bands). Engine code reads `.central`. Where one physical parameter was written on several lines,
  all of them now read the same field (rope-diameter cap: bulk + megalith; hauler file pitch: 3
  sites; upper check-course fraction: IER + flank deck; stacking workforce fraction: 2 sites;
  sheave minimum pitch: bulk + megalith). The five ramp headways remain literals until Item #4.
- **Verification:** all 198 `plans/**` × {central, pessimistic, optimistic} × {infinite_base,
  coupled} evaluations identical (verdict, years, headcount, every gate status, margin and violation
  text); `pyramids phase4/phase5/phase6` and `scripts/run_novel_insight_experiments.py` outputs
  identical apart from runtime fields; joint `±25%` pass fractions identical for all 30 Khufu plans;
  one-at-a-time effects of single-site constants identical.
- **Pre-existing drift found while verifying (not caused by this change):** regenerating
  `reports/novel-insights-experiments.json` from the committed `cadedb2`/`77f10c6` code already gives
  Exp 4 passing cells Sacsayhuamán `40/56` (committed report and key-insights Finding 3: `47/56`),
  Puma Punku `38/56` (`44/56`), Giza 200 t temples `4/56` (`8/56`), and Sacsayhuamán minimum passing
  width `16 m` (`12 m`); Phase 4 pessimistic-corner shadow price `+4.4 yr` (`+3.9`). The committed
  reports predate a v3.3 engine change; Finding 3 needs refreshing.
- **Reproduce:** `uv run pytest -q`; `uv run python scripts/constant_sensitivity_audit.py --joint 400`.

## 2026-12-21 — Cross-Review of v4.0 Commits B (`7dcc5ca`) and C (`268936b`) + Phase 0 (`c66be5e`)

Reviewer: Claude (different model from the author), after the fact; B and C were committed three
minutes apart without prior review.

- **B, verdict split:** `PHYSICALLY_BLOCKED` = any HARD_FAIL in G1–G5, a Micro-DES deadlock or a
  non-schedule G8 failure; `BUDGET_EXCEEDED` = failures only in G6/G7 (or G8 schedule). Consistent
  with the rule audit: no categorical rule sits in G6/G7. The rule audit's own keyword-based kinds
  mislabelled two G4 rules and now use the same gate split.
- **B, pass rate:** `compute_engine_constant_pass_rate` perturbs every engine field by `±25%`.
  Estimates move `51–59%` across seeds for Strict W1a at 300 draws (audit: `61%` at 400), so
  pass rates should be quoted with about `±5` points. Both implementations now clip to the declared
  `[low, high]`.
- **C, derived headway:** `headway = (sledge + rope train + safety buffer) / v_haul + turn dwell`,
  `v_haul = P_w / (F_pull + m_body·g·sin θ)`. Physically reasonable. Notes: (1) turn dwell is added
  to, rather than maxed with, the travel term — conservative; (2) S1 passes narrowly: IER `4° → 10°`
  gives `17.75 → 21.13 yr` (`1.19×` vs `1.15×` threshold); (3) at `7°` `06b` gives `19.38 yr`,
  inside Rosell Roig's published `13.8–20.6 yr`, but the 4 new parameters were chosen by an agent
  that had seen that range, so this is not validation; (4) C introduced 4 new unlisted literals,
  two of which flip a verdict at `±25%` (body mass `70 kg`, rank pitch `1.1 m`) — moved to
  `engine-constants.yaml` in Phase 0 with byte-identical fingerprints; (5) audit reports in C were
  stamped "`7dcc5ca` + uncommitted", i.e. not reproducible from a commit — regenerated on `c66be5e`.
- **C, tests:** two plans changed verdict and their tests were updated transparently
  (`02-hybrid` `26.8 → 27.5 yr`, BUDGET_EXCEEDED; blind funicular headcount `26.9k > 25k`,
  BUDGET_EXCEEDED). One assertion was loosened to `in ("PASS", "BUDGET_EXCEEDED")`.
- **Phase 0 docs:** removed the remaining overclaims in key-insights (Lehner "matching", "both
  camps are right", "matching real mudbrick ramps", "remains completely valid!"), noted the
  31 → 27 + 8 constant deviation in the pre-registration, added methodology rules 7 (cross-model
  review before merge) and 8 (enablers logged next to bans), and added an enabling-options ledger
  to the rule-ablation report.
- **Reproduce:** `uv run python scripts/constant_sensitivity_audit.py --joint 400`;
  `uv run python scripts/rule_ablation_audit.py`.

## 2026-12-21 — Phase 1 Merges: First Literature-Sourced Engine Constants (`6ffa560`–`69182b1`)

- **Process:** Gemini sourcers (blind, one item each) → 141 candidate sources → Claude verification
  (37 verified; `evidence/source-verification-log.md`) → two blind Gemini judges labelled each
  verified source DIRECT / CONVERTIBLE / PROXY (35/37 agreement) → merge rules §5 + M1 + M2, fixed
  in `docs/ai-workflow/phase1-sourcing-batch.md` §8 before any effect was computed.
- **Merged (tier T3, one commit each):**

| Field | Before | After [low, central, high] | Sources |
|---|---:|---|---|
| `rope_splice_efficiency` | 0.80 | [0.45, 0.70, 0.95] | Dana & Pearl 1922; IHSA 2012 SPG14 |
| `megalith_haulers_per_file` | 38 | [33.5, 43, 52.5] | Djehutihotep scene, 4 × 43 (Wilkinson 1837) |
| `hatnub_max_grade` | 0.25 | [0.2275, 0.29, 0.3525] | Gourdon et al. 2020 (~29%); Jarus 2018 (≥ 20%) |
| `quarry_haul_overhead` | 1.7 | [1.385, 1.81, 2.235] | Maloiy et al. 1986; Bastien et al. 2005 |

- **Held:** `shift_productive_frac_1shift` (sources give 0.40–0.64 of a *scheduled* day; the plan
  input `effective_shift_hours` is undefined as scheduled vs net), `hauler_rank_pitch_m` (single
  source), earthwork rates (per-worker; engine is site-wide). 31 of 35 engine constants remain
  placeholders.
- **Effect at central constants:** no verdict or duration change for any of 33 plans (198
  fingerprints); peak headcount `+0.1–1.8%` (Strict W1a `15,639 → 15,708`).
- **Effect on joint pass rates (400 draws), corrected after review:** the first version of this
  entry quoted a run whose sampler drew `central × U[0.75, 1.25]` clipped to the band, so sourced
  bands were not sampled as declared (Gemini rule-7 review). Fixed in `2e9373b` (uniform over each
  declared `[low, high]`). Before merges (`93bdec1`) → after merges with the fixed sampler
  (`2e9373b`): Strict W1a `61.3 → 70.2%`, zero-sheave `55.0 → 63.5%`, subterranean `58.2 → 66.8%`,
  geopolymer rescue `24.0 → 38.5%`, water-lock rescue `26.5 → 45.2%`, 1-bench speedrun
  `27.3 → 35.0%`, W3 high-tech `67.0 → 89.5%`, Houdin 2-shift `31.0 → 19.8%`, Rosell Roig IER
  `15.2 → 14.5%`, stealth v3.3 `8.0 → 16.2%`. Both the merges and the sampler change contribute
  (the sampler change alone alters clipped placeholder fields too), so these are not pure merge
  effects. Sampling noise is about `±3–5` points.
- **Other reports moved by the merges:** Exp 4 megalith sweep (43 instead of 38 haulers per file):
  Sacsayhuamán `40 → 44/56`, Puma Punku `38 → 40/56`, Giza 200 t temples `4 → 14/56` (now up to
  `+2%` grade); Exp 5 T3 Monte Carlo (splice `0.70`): Houdin `04b` `59.5 → 44.0%`, Rosell Roig `06b`
  `44.0 → 34.5%`. key-insights Finding 3 and the Exp 5 column note updated.
- **Reading:** Hatnub-ramp plans gain because the sourced Hatnub band sits higher than the
  placeholder; rope-heavy sheave plans lose because the sourced splice band reaches `0.45` (knots
  and hitches), which may not describe how sheave-rigged plans terminate ropes. Both are open for
  the Phase 2 trial.
- **Reproduce:** `uv run python scripts/constant_sensitivity_audit.py --joint 400`.


## 2026-12-22 — One Two-Shift Multiplier, Gate Split, Corrected Findings & Second Sourcing Round

Working tree on top of `f0c8707`. Written by one model (Claude); **not yet cross-reviewed** as
methodology rule 7 requires before engine changes land.

- **Gate split (no behaviour change):** `engine1/gates.py` became one module per gate plus
  `gate_common.py`. All 198 evaluations (33 plans × 3 corners × 2 supply modes) are identical before and
  after, and the joint audit is unchanged. (Corrected later that day: this entry also said that all rule
  introduction dates were unchanged. That was wrong; see the next entry.)
- **Two-shift multiplier:** lifting used `1.35`, but the quarry (`supply.py`) and the Micro-DES still used
  the pre-`v3.2` value `1.55`. All three now read `two_shift_daily_multiplier`. No verdict changes. The
  one-bench speedrun goes `13.08 → 14.72 yr` and the subterranean wildcard `16.84 → 17.60 yr`. The feasible
  share of the 2,000-point sweep goes `30.3 → 26.7%`. `G8` keeps `1.55` (lamp-lit work, uncited).
- **Headcount is not a minimum (Exp 8):** Strict W1a reports 15,708 people at its own 35,000 cap and
  passes in the same `21.06 yr` at a 13,500 cap. The earlier claim that it fails below ~15.6k was wrong.
- **Quarry-bound or lift-bound:** Strict W1a is still quarry-bound at two benches and lift-bound from three;
  `04b` and `06b` are lift-bound from two. The earlier claim that two benches flip Khufu to lift-bound
  holds only for the latter two.
- **Blind funicular:** listed as surviving in key-insights, but `BUDGET_EXCEEDED` since `v4.0`
  (27,020 people against its 25,000 cap).
- **Menkaure (Exp 1b):** rough faces take 14.0–42.7 yr in total and smoothed faces 22.9–79.0 yr across the
  5–25 cm³/hr pounding band. The ~2× ratio follows from the assumed dressing inputs, so the finding was
  moved down and reworded.
- **Sourcing round 2:** six fields searched, two qualified. `max_haul_speed_m_s` `0.55 → 0.67` is merged
  with no verdict change; the one-bench speedrun's joint pass rate goes `35.0 → 26.5%` and Houdin's
  `19.8 → 18.8%` (sampling noise is ±3–5 points; not attributed to the merge).
  `rope_diameter_cap_m` `0.11 → 0.0647` qualifies but is withheld for the project owner.
- **Rope limit (Exp 9):** at 64.7 mm all three passing families are blocked as rigged. Strict W1a passes
  again with 20 × 60 mm ropes. The Grand Gallery plans fit at most 27 ropes and reach a safety factor of
  1.32 against 1.50.
- **Tura rope:** described here earlier as 4,500 years old. Lucas (1948) gives no date; a radiocarbon date
  of 2130 ± 150 years is reported second-hand. Its diameter is also disputed (6.4 or 8 cm), which affects
  the 18 MPa lower strength bound. That primitive is unchanged.
- **Reproduce:** `uv run python scripts/run_novel_insight_experiments.py`; `uv run pyramids phase4`;
  `uv run python scripts/constant_sensitivity_audit.py --joint 400`;
  `uv run python scripts/rule_ablation_audit.py`.


## 2026-12-22 — `v4.1`: Four AI Reviews Overturn the Three Khufu Passes

Working tree on top of `f0c8707`. Four reviewer agents and the author are all Claude models. **No human and no
other model has reviewed these changes**, which methodology rule 7 requires before they are committed.

- **Result:** no Khufu plan based on ancient methods passes (`giza-khufu`, coupled supply, Micro-DES, 100
  shocks). Only `11-w3-ancient-high-tech-hybrid` does. The plans were not redesigned.

| Plan | Before | After | Cause |
|---|---|---|---|
| `agent3-strict-w1a-v7` | PASS, 21.1 yr | `G3`, 21.7 yr | Ramp slides on the face: safety factor 0.47 by friction, 1.20 needed |
| `04b-houdin-steelman-2shift` | PASS, 16.0 yr | `G6`, `G7`, 33.7 yr | One helix had been counted as four |
| `06b-rosell-roig-steelman` | PASS, 19.3 yr | `G2`, 15.2 yr | Channel pitch 3.33 m at Course 184; 9.16 m needed |
| `agent1-blind-balanced-funicular-v6` | `G7`, 16.8 yr | `G2`, `G7`, 15.9 yr | Same channel overlap; 27,382 people against 25,000 |

- **Relaxed rules:** corner time no longer includes the safety gap; Course 1 is not tested on the ramp.
- **Seating (Exp 10):** Strict W1a passes from 77 kPa of declared seating on the face and the zero-sheave zigzag
  plan from 28 kPa. No source for an achievable value has been collected.
- **Rosell Roig:** `06b` uses four two-way 7.2 m channels to the top. His design uses 3.8 m one-way channels,
  four to Course 183, two to 198 and one to 203 (arXiv:2511.06112). The failure applies to `06b` only.
- **Meidum, Bent, Red:** the outside-ramp archetype now fails `G3` there too; Djoser passes (stepped).
- **Phase 4 sweep:** 0 of 2,000 variants of `04b` pass (26.7% before).
- **Pre-registered S1 is no longer met:** 1.14× against 1.15×. The threshold is unchanged.
- **Haul speed withdrawn:** the 0.67 m/s merged earlier today came from a 15 s burst, apparently on rollers.
  `max_haul_speed_m_s` is back to 0.55 [0.4125, 0.6875], unsourced. 31 of 35 constants have no source.
- **Rope:** the 11 cm limit stays as a modelling limit. Ropes above 8 cm, the thickest reported Egyptian find, are
  labelled unattested. Exp 9 reports 6.5, 8 and 11 cm.
- **Rule dates:** the gate split had moved the introduction date of at least three rules (fuel, timber, schedule).
  The audit script now dates rules by content and marks new ones "uncommitted".
- **Withdrawn claims:** the Course-1 traction "pinch" (Finding 5) and "more workers do not help" as a finding
  (it follows from fixed site-wide rates).
- **Settings:** misspelled plan keys are rejected; `pyramids eval` checks `G7` unless `--no-supply` is given.
- **Tests:** `tests/test_rule_boundaries.py` checks 92 of 106 rules just inside and just outside their limit; the other
  14 are listed in `tests/data/rule_boundaries.json`.
- **Reproduce:** `uv run pyramids phase4`; `uv run pyramids phase6`;
  `uv run python scripts/run_novel_insight_experiments.py`;
  `uv run python scripts/find_rule_boundaries.py`; `uv run pytest`.

---

## 2026-12-22 — `v4.2`: Four AI Design Runs, the Gaps They Found, and a Rerun Without Redesign

Working tree on top of `f0c8707`. Designers, author and reviewers are all Claude models. The designers could read the
repository, so they were not blind. **No human and no other model has reviewed these changes**, which methodology
rule 7 requires before they are committed.

- **Runs:** four agents designed Khufu plans against `v4.1`; all four passed there (the Traditionalist only with
  declared seating). Plans, logs and helper scripts are in `plans/agent-runs/2026-12-22-*`.
- **Rerun:** the rules below were changed after reading their reports, then the same files were evaluated again
  (`giza-khufu`, coupled supply, Micro-DES, 100 shocks, seed 42).

| Plan | `v4.1` base / P90 | `v4.2` base / P90 | `v4.2` verdict | Joint draws (400) | Same, with pull, friction and rope |
|---|---|---|---|---:|---:|
| `mode-a-engineer` | 19.4 / 26.1 yr | 17.3 / 23.8 yr | PASS | 87% | 62% |
| `strict-w1a-traditionalist` | 21.6 / 26.4 yr | 20.3 / 25.3 yr | PASS (seating ≥ 22 kPa; 31 declared) | 90% | 60% |
| `w6-wildcard-resonant-swings` | 21.8 / 27.2 yr | 22.3 / 27.7 yr | PASS | 74% | 49% |
| `wildcard-inheritor` | 20.1 / 25.9 yr | 18.1 / 23.6 yr | `G2`: reuses a ramp it still needs | 0% | 0% |

- **What-ifs, not archived as plans:** Inheritor with its ramp kept: PASS, 17.4 / 22.9 yr, 84% / 65% (fails since `v4.3`, below). Dreamer in
  dry 2560 BCE with 4,000–16,000 m³ of frame timber in total instead of the flat charge: PASS, 22.3 / 29.4 yr, on
  time in 93% of shocks against its 30-year limit; with the flat charge it fails on timber.
- **Pulling force:** at 150 N all three passing plans still pass; at 118 N all three fail `G5`.
- **Rules added:** ramp footprint with walls; hairpin leg overlap; sliding of zigzags from Course 1; reuse of a ramp
  still in use; filling of open channels; machine width; seating reported as unattested.
- **Charges corrected downward:** tall stone ramps billed as solid stone when cheaper; narrow zigzags; declared timber.
  These helped several plans. Both ramp plans now rest on a solid stone ramp to 65 m whose stability check uses
  two unsourced numbers (1:10 sides, 0.10 g).
- **Earthworks:** one crew sets both time and headcount. Four new unsourced constants replace two; 33 of 37 have no
  source.
- **Pull band:** low end 150 → 118 N (Rankine, p. 252, read from OCR). Central value unchanged at 190 N, without
  a direct source.
- **Other plans:** no verdict changed from blocked to pass or the reverse among the 30 older Khufu plans. The
  zero-sheave zigzag plan no longer passes with seating, because its hairpin legs overlap. Strict W1a still needs
  77 kPa.
- **Pre-registered S1 moved further from its threshold:** 1.03× (1.14× in `v4.1`) against 1.15×. Filling the longer, gentler
  channels takes more time and offsets their faster hauling. The threshold is unchanged. The expected-failure mark had
  hidden an ordering check that also failed; the test is now split in two.
- **Not fixed:** ramp crossing the quarry and total quarry volume (done in `v4.3`, below); timber checked against loads; back wall of open
  channels; capstan and megalith-lever rules the designers called too strict; `G8` heading model.
- **Reproduce:** `uv run pyramids phase5`; `uv run pytest tests/test_v42_design_run_fixes.py`;
  `uv run python scripts/constant_sensitivity_audit.py --joint 400`;
  `compute_engine_constant_pass_rate(..., n_draws=400, vary_human_and_rope=True)` for the last column.

---

## 2026-12-22 — `v4.3`: Does a South Ramp Cross the Main Quarry?

**Limits, written before the check was coded or any plan was run against it:**

- **North edge of the quarry.** Lehner (as quoted by Reader) puts it at the line of Khafre's causeway. On OpenStreetMap
  data that line, drawn between Khafre's upper temple and his valley temple, passes 268 m south of Khufu's base on the
  pyramid's axis, 239 m at its west side and 297 m at its east side. The first mapped cut face further south starts at
  314 m. Band: **[240, 268, 314] m** from the base edge.
- **Rock removed.** 2,760,000 m³ (AERA after Lehner 1985), which AERA calls an approximation. Band ±20%, our own placeholder:
  **[2.21, 2.76, 3.31]M m³**.
- **Ramp foot.** Ramp height / grade, minus the part that lies over the pyramid's sloping face.
- **Rock under the ramp** cannot be quarried while the ramp stands. Width: the ramp's base plus a setback on each side of
  [0, 13, 26] m (up to the mean depth of 26 m; no source).
- **Need.** Core stone plus ramp stone, with the engine's existing rework and 12% waste.
- **Verdict.** Checked twice: while the ramp stands (stone up to its top, rock under it excluded) and in total. More than
  the central volume: `MARGINAL`. More than the high volume: fail (`G7`). Crossing the quarry alone is not a failure,
  because a ramp can stand on rock that has not been cut yet. Other quarry fields existed (Klemm and Klemm), but nobody
  has measured their volume, so they are not counted.

**Result (same day, after the limits above were fixed; no plan was changed):**

| Plan | Ramp foot | Over quarry | Rock blocked | Needed with ramp up / total | Verdict |
|---|---:|---:|---:|---:|---|
| `mode-a-engineer` | 515 m | 247 m | 0.36M m³ | 2.55M / 3.00M m³ | PASS, `G7` `MARGINAL` (−8% against central) |
| `strict-w1a-traditionalist` | 245 m | 0 | 0 | 2.90M m³ | PASS, `G7` `MARGINAL` (−5%) |
| `w6-wildcard-resonant-swings` | — | 0 | 0 | 2.39M m³ | PASS (+16%) |
| `wildcard-inheritor` | 546 m | 278 m | 0.41M m³ | 2.63M / 3.08M m³ | still blocked by `G2` |

- **Worst edge and setback together** (240 m, 26 m): the Engineer still passes; the Inheritor also fails `G7`.
- **Correction to the `v4.2` entry:** the Inheritor with its ramp kept no longer passes. Its ramp then stands to the end and
  blocks 0.41M m³, so 3.49M m³ would be needed against a high volume of 3.31M m³.
- **Older plans:** `02-hybrid-external-ramp` also fails the new rule; no older plan changes between blocked and pass.
- **Possible bias against the ramps:** stone the Engineer reuses from its ramp (up to 35%) earns no credit. The limits were
  fixed without it, so it was not added afterwards. With full credit its need would be about 2.8M m³.
- **Sources:** [AERA](https://aeraweb.org/great-pyramid-quarry/) (volume, 30 m maximum depth, "The sides of the quarry align
  with the sides of the Khufu Pyramid"); Hawass, "Pyramid Construction", pp. 54–58; Lehner on the causeway, quoted by
  Reader, not checked in the original; OpenStreetMap for the distances. Lehner (1985) itself could not be reached.
- **Reproduce:** `uv run pytest tests/test_v43_quarry.py`;
  `uv run pyramids eval plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml --micro-des --shocks 100`.

---

## 2026-12-22 — `v4.4`: Ramps of Rubble and Clay Instead of Cut Stone

**Limits, written before the code and before any run:**

- **Why.** The ramp remains found south of the pyramid are two low walls of stone rubble and tafla (desert clay), with sand and
  gypsum between them (Hawass, "Pyramid Construction", pp. 57–58). The 2026-12-22 plans use cut stone.
- **Shape.** A road on top and sloping sides. The sides are as steep as a slip-surface calculation (log-spiral, Chen 1975)
  allows with a safety factor of 1.3, the TxDOT minimum for ordinary slopes. Existing haul load of 15 kPa included.
- **Strength.** Friction angle: the existing [32, 35, 38]°. UFC 3-220-01 Table 8-3.1 gives above 31° for clayey and above 34°
  for silty gravel. Cohesion **[0, 14, 50] kPa**: the table gives no value for gravels, so 0 is the low end; 14 is
  its wet value and 50 its as-compacted value for a sand, silt and clay mix. All three will be reported.
- **Stone in the rubble.** By definition gravelly soil with clay is 50% to 88% coarser than fines: **[0.50, 0.69, 0.88]** of the
  mass is limestone, the rest clay and gypsum from elsewhere.
- **Where the stone comes from.** Quarry waste first (the engine's 12%). Anything more is dug from the main quarry, at half
  the labour of blocks (the engine's existing rate for soft rubble), and counts against its volume.
- **No reuse.** Rubble cannot become core blocks, so the ramp stands to the end and is then removed.
- **Not modelled.** Tall outer walls of rubble, because no strength was found for them.
- **Runs.** The three ramp plans, changing only the ramp's material and dropping its reuse. Nothing else is adjusted.

**Result (same day; reproduce with `uv run python scripts/rubble_ramp_variants.py`):**

| Plan | Cut stone | Rubble, 0 kPa | Rubble, 14 kPa | Rubble, 50 kPa |
|---|---|---|---|---|
| `mode-a-engineer` | PASS, 0.53M m³ ramp | fails G1, G2, G7; 1.80M | fails G1, G2, G7; 1.45M | PASS, 1.05M, 17.0 / 23.8 yr |
| `strict-w1a-traditionalist` | PASS, 0.44M | fails G2, G3; 1.04M | fails G2, G3; 0.87M | fails G3; 0.68M |
| `wildcard-inheritor` | fails G2, 0.59M | fails G1, G2, G7; 1.97M | fails G1, G2, G7; 1.59M | PASS, 1.16M, 16.6 / 22.9 yr |

- **Rubble does not remove the shortage for the long ramps.** The sides must slope, so the ramp becomes two to three times
  larger and blocks more of the quarry. At 14 kPa the Engineer needs 2.94M m³ with 2.24M m³ free (central volume).
- **It does for the steep ramp.** The Traditionalist's need falls from 2.90M to 2.65M m³, below the measured 2.76M m³. The
  plan still fails: its rope posts need solid stone (`G3`, an existing rule) at any rubble strength.
- **Tipping point:** the Engineer passes from about 35 kPa, the Inheritor somewhere between 40 and 50 kPa. No strength has
  been measured for the Giza ramp material, so this is the number to look for.
- **Which failures are solid.** `G1` rests on a spoil capacity of 1.2M m³ that has no derivation, and `G2` on a 90% face-width
  rule. The Engineer's `G7` failure at 14 kPa does not depend on those, but disappears if the rubble is only 50% stone.
- **Two corrections made before the runs:** side slopes are computed at each height instead of once for the tallest
  point, and the rock blocked by a ramp uses its average width over the quarry, not its widest. The second lowers the
  `v4.3` blocked volumes slightly (0.37M to 0.36M, 0.43M to 0.41M m³); no verdict changed.
- **Not modelled:** rubble walls inside or outside the ramp, a stone strip for the rope posts, erosion and settlement.
  Fill in the older ramp types still draws nothing from the quarry.
- **Sources:** [UFC 3-220-01 Table 8-3.1](https://buildingcriteria1.tpub.com/ufc_3_220_01n/ufc_3_220_01n0084.htm);
  [TxDOT](https://www.txdot.gov/manuals/brg/geo/chapter-7--slope-stability/section-2--analysis-and-design.html); Hawass as above.

---

## 2026-12-22 — `v4.5`: A Limit Without a Source No Longer Fails a Plan

**Why.** The user objected that the model kept ruling plans out and was then adjusted. New rules had been found mostly by looking for
holes in passing plans, and only 1 of 101 rules cited a source next to it. From now on a change needs a reason from outside the pyramid
results: a source, a calculation error or a measured case.

**Decided before the code was changed; no pyramid plan was run until all fixes were in:**

- **Fails a plan:** impossible geometry; a calculated load above the calculated strength (safety factor below 1); contradicting
  the plan's own declared limits (time, workforce, animals, payload, climate).
- **Becomes a stated condition:** everything that rests on a chosen number: safety margins between 1 and the target, crowding and
  spacing allowances, supply ceilings, spoil capacity, the 20% quarry margin, grade caps, and the largest documented
  case (one example is not a maximum). The plan's verdict is then `CONDITIONAL`: possible, if each listed condition holds.
- **Crew packing.** Block crews used 28 people per metre of lane, beam crews 43 per rope file at 0.85 m. Both now use the
  second, which has a source for the 43 (the Djehutihotep scene). Files are limited by lane width and rope count.
- **Reused ramp stone** is subtracted from the stone to be quarried.
- **Ramp fill** of the older ramp types is described in the evidence file as limestone rubble and clay, so its stone now comes from
  quarry waste first and then from the quarry, like `rubble_clay_embankment`.
- **Rope posts in rubble** no longer get an invented safety factor of 0.85; the concern stays as a condition.

**Done:** 83 limits now set conditions instead of failing a plan; the four calculation changes above are in; one unsourced constant
(28 haulers per metre) was removed. Four things no gate checks are now stated as conditions for every plan: a tall dry-stone ramp
treated as one block, a declared bond with the face, scaffolding near the top, and the motion of a novel machine.

**Side effect to know about:** robustness percentages now count draws that stay possible without a new kind of condition, so they
cannot be compared with earlier versions. The test suite evaluates archived plans, so their new labels were seen
(the three passing plans are now `CONDITIONAL`). No limit was changed after that. All reports except the cross-site one, which the
tests rewrite, are still from `v4.4`.

**Not done:** searching again for sources for the conditions; an independent review.

### How the real cases will be used (written before any case file was opened)

1. Two agents collect measured cases. They write the conditions and the outcomes to separate files. The outcomes stay unopened.
2. Cases are sorted by the SHA-256 of their id. Every third one is held out and not used for any correction.
3. For each case the prediction is written down first: a low, central and high value from the engine's own ranges, with the engine version.
   A case the engine cannot express is recorded as such, not dropped.
4. **Hit:** the measured value lies inside the predicted range. **Miss:** outside it. **Uninformative:** the high value is more than
   four times the low one. **Bias:** the median of measured / predicted is below 0.67 or above 1.5.
5. Cases whose outcome Claude may already know, or that this project already used, are labelled not blind and counted apart.
6. After corrections, the held-out cases are predicted once. That result is reported whatever it is. Only then are the pyramid plans rerun.

**First real-case result (2026-12-22, hauling, `v4.5`):** the engine asks for more people than measured short pulls used, and it treats
rollers as costing no handling time. See `docs/real-cases.md`. Predictions: `uv run python scripts/predict_real_cases.py` (refuses to
overwrite the saved file). Nothing was corrected yet.

## 2026-12-22 — `v4.6`: Corrections From Measured Jobs, Not From Pyramid Plans

Reasons written before coding. No pyramid plan was run to choose a value. Scores of the uncorrected engine: `docs/real-cases.md`.

| Engine value | Old | New | Outside reason |
|---|---|---|---|
| Earth moved per worker-day (m³) | 1.2 / 1.6 / 2.0 | 0.97 / 1.6 / 3.2 | Low: measured turf work (case B1). High: top of the hand-labour sources already noted (1.4–3.2). Case B2 (5.9, wheelbarrows, doubtful load) is not used |
| Ramp masonry laid per worker-day (m³) | 0.6 / 0.8 / 1.0 | 0.57 / 0.8 / 1.45 | Gillette's range, whose top is case C2. Central kept, because C2 had iron tools and a derrick |
| One lever step (s) | 1800 fixed | 1800 / 2700 / 3600 | Case D2 took 3600 s for 1.2 t at a first attempt. The old value had no source and stays as the low end; the centre is the midpoint |

Not changed, with reasons: the quarry rate (A2 used explosives; dimension stone was a hit), stone dressing (A1 gives no removed volume),
and the 25 minutes to place a block (D2 placed a stone on top of free-standing uprights, a different task).

**Friction (`v4.6`), from force measurements only** (`evidence/real-cases/friction-evidence.json`):

- New values: sled on ground 0.38 / 0.46 / 0.64, dry timber 0.10 / 0.27 / 0.48, greased timber 0.036 / 0.075 / 0.164, rollers on rails
  0.02 / 0.03 / 0.04, rollers on ground 0.20 / 0.30 / 0.40 (rollers: one secondary source).
- Rollers on a ramp: 0.08 / 0.11 / 0.15 becomes 0.03 / 0.11 / 0.30. The old narrow range had no source.
- **Unchanged:** wet clay on sleepers (0.14 / 0.18 / 0.24), the surface most pyramid plans use. No force measurement was found for it.
  Greased timber slides more easily, but no plan declares or supplies grease.
- **Not modelled:** time and people to carry rollers forward. No measurement was found.
- Case H02 (greased rails) will now be predicted lower. That is a correction from Coulomb and Morin, but H02 is no longer a test.

**Pulling force (`v4.6`):** kept up for hours, 118 / 190 / 240 N becomes 110 / 120 / 196 N. Rule: the median of the nine published values, as
for ground friction. Earlier runs had shown that the then-passing pyramid plans passed at 150 N and failed at 118 N. That was known when this was
chosen, so a rule was used and not a judgement. The change is **stricter**, the opposite of what the crew counts of the correction cases
suggested: those were mostly short pulls. Pulls of seconds (300 / 380 / 480 N) agree with measurements and stay.

**Rollers:** plans that use them now carry the condition that carrying rollers forward is not charged (case H11).

### Final test on the held-out cases: rules fixed before opening

- Trials of a few metres use the force for pulls of seconds; jobs of hundreds of metres use the force kept up for hours.
- Crews with many women: force times 0.83 to 1 (measured ratio 0.83, evidence file). Children cannot be expressed; adults are assumed.
- Scoring as before. The result is final whatever it is.

### Result: the one rerun of the pyramid plans (`v4.6`)

- Engineer, Traditionalist and Dreamer: `CONDITIONAL` (16.7, 20.2 and 22.4 yr). Inheritor: blocked at `G2`. The four older family plans stay blocked or over
  budget. Straight ramp to the top: 75 yr (35 before), because its loose fill now has to be quarried.
- Final test on held-out cases: 6 hits, 9 misses, 5 uninformative (`docs/real-cases.md`).
- **Meaning:** the conditions, not the verdicts, are now the result. Building times are not validated.
- **Known weak spot:** a crew far beyond the room available is still only a condition (`07-herodotus-levers-only`: 4,086 people where 215 fit).
- Three limits still have no search for a source behind them: spoil capacity, the 90% ramp width and the summit rule.
- Not reviewed by another model or a human.

Reproduce: `uv run python scripts/predict_real_cases.py`, `uv run pyramids phase4`, `phase5`, `phase6`, `scripts/verdict_tipping_points.py`,
`scripts/rubble_ramp_variants.py`, `scripts/constant_sensitivity_audit.py --joint 400`.

## 2026-12-23 — `v4.7`: Crews Must Physically Fit, and Crews Must Get Round Bends

An outside commenter pointed out that a crew far too big for its space was only a condition. Rules written before coding:

1. **Hard limit.** A plan fails if its crew cannot stand in the space the plan itself declares, even shoulder to shoulder: people x 0.21 m2 is more
   than lane or corridor width x the pyramid's side length at that height. For crews on the open deck: more than the whole deck. 0.21 m2 comes from
   Fruin's body ellipse (0.46 x 0.61 m, 0.22 m2) and crowds observed at 4.7 people per m2. A fixed multiple of the packing
   limit ("twice") was considered and rejected, because that number has no source. The packing limits stay conditions.
   Known in advance: plan `07` (4,086 people, 5 m corridor, about 133 m side) will fail this. The passing plans are far from it.
2. **Bends (condition).** On ramps that turn, the hauling crew walks ahead of the sledge. If the crew is longer than the turning pad, it must pull round a post, where rope
   friction (`rope_capstan_mu_fixed_wood`) raises the force by exp(mu x angle), or move the sledge the last metres with levers. The extra people are not charged, so
   the plan carries a condition with the numbers. A second condition applies where the crew is longer than a whole side.

**Correction to the comment:** softening did not hide the lower pull. The two ramp plans have no crowding condition at 120 N. The packing limit itself changed
in `v4.5`, from 28 people per metre of lane (no source) to 43 per rope file (one Egyptian scene). Under the old limit both main ramps would be
over: 120 people against 106, and 160 against 137. The new limit rests on one picture and needs outside review.

**Result (`v4.7`):** `07-herodotus-levers-only` goes from over budget to blocked. No other verdict in the Khufu baselines or archived runs changed; times did not change.

- The Engineer has six conditions, the Traditionalist six. On the Traditionalist's hairpins the crew of 65 is 36 m long against a 4.4 m pad. Pulling round a post
  would take 196 people where 86 fit, so its crews need levers or another way to turn. From course 196 (Engineer: 199) a crew is longer than a whole side.
- **Open:** bends should cost extra people. (Corrected in `v4.8`: time per turn was already charged.)
- Not reviewed by another model or a human.

Reproduce: `uv run pyramids eval plans/agent-runs/2026-12-22-strict-w1a-traditionalist/plan.yaml`.

## 2026-12-23 — `v4.8`: Nobody Has Measured How Long a Sledge Takes to Turn, and It Decides the Ramp Plans

**Correction to `v4.7`:** that entry and the pages based on it said turns cost no time. They do: 2 minutes per right angle and 3.5 per hairpin, plus the time for the
crew to clear the pad, all without a source. Only the extra people are not charged.

**Search result.** No measured time was found. What exists:

| Source | Turn | Time | Kind |
|---|---|---|---|
| [NOVA, *This Old Pyramid*](https://www.pbs.org/wgbh/nova/transcripts/1915mpyramid.html) (Lehner and Hopkins) | "Fairly small" block, 90 degrees, on a ramp | Not stated. They stopped, re-rigged the ropes, and part of the crew pulled back down the ramp | Filmed trial; it worked |
| [Choi and Dubray 2026](https://www.preprints.org/manuscript/202610.0852) | Block swung round a stone post without stopping | 0.5 min | Assumption; they state it has never been measured. Preprint |
| [Rosell Roig 2026](https://arxiv.org/pdf/2511.06112) | 90 degree pivot | 2.8 min median, from "about 3-4 min" credited to Stocks 2003 | Model value. We could not confirm that Stocks timed a turn |
| Choi and Dubray 2026 | 54 to 80 t beam turned on the spot with levers | 30 min, worst case 90 | Assumption |

**Change, decided on this table and not on plan results** (their sensitivity to turn time was already known when this was written): the centre stays, since nothing measured
replaces it. The ranges become those of the published assumptions: right angle 30 / 120 / 240 s (was 90 / 120 / 150), hairpin 30 / 210 / 480 s (was 157.5 / 210 / 262.5;
the high end is two right angles). The bend condition now says the time is unmeasured.

**Result (`v4.8`):** no verdict or central time changed. With all else at central values the Engineer goes over 27 years above **5.6 minutes** per right angle and the Traditionalist
above **6.4** (hairpins in proportion, 11 min). At 4 minutes they take 22.4 and 20.9 years. In the joint audit 94% and 100% of draws stay possible. The turn time is
therefore the input most worth measuring; a test needs a sledge of about 2.5 t, a ramp, a post and a stopwatch.

**Found on the way, not used yet:** two more measured lever lifts. [Hussey-Pailos 2005](https://ufdcimages.uflib.ufl.edu/UF/E0/00/94/24/00001/UFE0009424.pdf): 2,530 lb up one tier in under
a minute with a purpose-built device. Isler (2001, p. 252, quoted there): a 2-ton block up one tier in an hour and a half with an inexperienced crew. The engine's lever step
(30 / 45 / 60 min) is narrower than that and should be revisited.

Not reviewed by another model or a human.

## 2026-12-23 — `v4.9`: Five Timed Lever Lifts Disagree by a Factor of About Ninety

Written before any plan was run with the new range.

| Trial | Load | Height | Time | People | What the time covers |
|---|---|---|---|---|---|
| [Hussey-Pailos 2005](https://ufdcimages.uflib.ufl.edu/UF/E0/00/94/24/00001/UFE0009424.pdf), two-lever frame | 1.15 t | One tier | Under 1 min | Not stated in the parts read | Lift and swing onto the tier, second day. Placing the frame, harness and levers is described separately |
| Hodges and Keable 1989, quoted by [De Haan 2009](http://www.leatherandshoes.nl/wp-content/uploads/2020/12/De_Haan_2009_6_2.pdf) | 2.5 t (De Haan) or 1 t (Hussey-Pailos) | 0.81 m | 200 s, plus 20 s sideways | 4 on levers, 2 packing | Lift and shift on uniform concrete packing blocks |
| [Mullers and others 2022](http://www.enim-egyptologie.fr/revue/2022/13/Mullers_ENiM15_p245-264.swf.pdf), tilting cage | 2.37 t | 0.40 m | About 4 min | 10 | Lift only |
| Case D2, dolmen capstone (`docs/real-cases.md`) | 1.2 t | 0.75 m | 60 min | 6 on levers, plus others | Lift on a timber crib, first attempt |
| Isler 2001, pp. 251-252, quoted by Hussey-Pailos | 2 t | One tier | 90 min | Not stated in the parts read | Whole move on a timber crib, first try |

Hodges and Keable, and Isler, were read only as quoted. The two quotations of the Keable load contradict each other; Hussey-Pailos says the 2.5 t attempt was abandoned.

**Change:** one lever step, 30 / 45 / 60 min, becomes **3.7 / 45 / 90 min** (220 / 2700 / 5400 s).

- Low: Hodges and Keable, the fastest trial that times both the lift and the sideways move. The under-1-minute lift is left out because placing the frame is not in it.
- High: Isler, the slowest.
- Centre: **kept, and still a judgement.** The fast trials time a lift, not a repeated cycle of fetching, rigging, lifting, handing on and resting. The slow ones are first attempts.
  No trial gives a practised crew's full cycle. The median of the five, about 7 minutes for 0.7 m, would make every lever plan faster on lift-only times, so it is not used.

Not changed: 14 people per lever station, although the trials used 6 to 10. Block mass and step height still do not affect the time.

**Result (`v4.9`):** no verdict and no central time changed. Years to build by minutes per lever step, all else at central values:

| Plan | 3.7 | 15 | 30 | 45 (used) | 90 | Share of stone moved by levers |
|---|---:|---:|---:|---:|---:|---:|
| Engineer | 16.7 | 16.7 | 16.7 | 16.7 | 16.8 | 0.02% |
| Traditionalist | 20.2 | 20.2 | 20.2 | 20.2 | 20.2 | 0.01% |
| Dreamer | 22.0 | 22.1 | 22.2 | 22.4 | 23.1 | 0.14% |
| Levers only (`07-herodotus-levers-only`) | 15.7 | 15.7 | 26.1 | 38.2 | 74.6 | 100% |

- Lever speed is not a weak point of the new designs. Whether levers can work at all from their narrow top steps still is.
- For levers alone it decides the schedule: the 27-year limit is crossed at about 31 minutes per step. A separate
  [2026 preprint](https://www.preprints.org/manuscript/202609.1287) (not peer reviewed) puts its own threshold between 25 and 30 minutes. Its text was read before our plans were run.
- So "levers alone take 38 years" is **not** a finding: it follows from a centre value that is a judgement. That plan is blocked at every speed
  because its heaviest beams need 4,086 people in a corridor that cannot hold them. A levers plan with another route for the granite is tested in the next entry.

Reproduce: `uv run python scripts/lever_time_limits.py`. Not reviewed by another model or a human.

## 2026-12-23 — Levers for the Blocks, a Ramp for the Granite (`v4.9`, engine unchanged)

New plan `plans/agent-runs/2026-12-23-levers-granite-ramp`: baseline 07 with the Engineer's 65 m granite ramp, and levers on the three faces it leaves free.
Both changes were fixed before the first run, and nothing was tuned afterwards.

- **Nothing physical blocks it any more.** The old plan failed on its granite beams, not on the ordinary blocks.
- **Lever speed decides it.** 41.5 years at the central 45 minutes per step (`BUDGET_EXCEEDED`), 28.6 at 30, 20.0 at 20, and 18.5 at 15 or less, where the quarry sets the pace.
  It fits the 27-year limit up to **28.1 minutes**. The timed trials fall on both sides: 3.7 minutes and 60 to 90.
- With random delays, 98% of runs finish in time at 15 minutes, 93% at 20 and 27% at 25.
- When all constants vary together, 25% of draws are possible.
- **Largest open condition:** every step is shallower than the block it carries, taking blocks as cubes, so staging is needed all the way up. It is neither designed nor charged.
- **Engine error found (fixed in `v4.10`, next entry):** for levers the engine reserves full crews (14 per course per lane) but reports 45% of them. This plan's 18,373 people should be
  nearer 29,000; food, water and fuel are undercounted too. The same applies to baseline 07 and to every plan with levers at the tip.

Reproduce: `uv run python scripts/lever_time_limits.py` and
`uv run pyramids eval plans/agent-runs/2026-12-23-levers-granite-ramp/plan.yaml --micro-des --shocks 100`. Not reviewed by another model or a human.

## 2026-12-23 — `v4.10`: Counting Lever Crews Correctly

Written before any plan was rerun. The reasons are arithmetic, not plan results.

| | Before | Now | Reason |
|---|---|---|---|
| People reported | 45% of the crews that were reserved | All of them | The model runs every step of a lane at once, so every step needs its crew. The 45% dates from `v2.6`, without a reason |
| Steps that need a crew | Every step from the ground | Steps from the start of the lever phase | Levers that start at Course 200 get their blocks from a ramp; no lever crews stand below them |
| Faces in the 2D spot check | Always four | The faces the plan declares | Engine 1 already used the declared faces; the check had its own copy of the formula |

Both parts now call one function, `lever_stations`. Unchanged, and still without a source: 14 people per step, and one lane per 16 m of face.
The first change raises the headcount; the second lowers it and allows more lanes where levers work only near the top.

**Result (`v4.10`):** no plan's overall verdict changed. Headcounts moved in both directions:

| Plan | People before | People now | Years |
|---|---:|---:|---|
| Levers with a granite ramp | 18,373 | **33,029** (cap 35,000) | 41.5, unchanged |
| Levers only (baseline 07) | 17,091 | 31,746 | 38.2, unchanged |
| Dreamer | 17,314 | **12,908** | 22.4, unchanged |
| Reference outside ramp (`2026-12-21-mode-b-strict-w1a-hatnub`) | 19,701 | 18,110 | 18.6, unchanged |
| Hydro-roll tower (`2026-12-21-w6-wildcard-hydro-roll-tower`) | 23,376 | 24,519 | 26.2 to 20.6 |
| Engineer / Traditionalist | 16,016 / 12,589 | 16,016 / 12,565 | Unchanged |

- One gate result changed: `wildcard-subterranean-g8-khufu-v1` no longer breaks its 20,000-person limit (20,079 becomes 19,232). It stays blocked by G2 and G3.
- The levers-with-granite-ramp plan still fits 27 years up to 28 minutes per step. When all constants vary together, 14% of draws are possible instead of 25%,
  because its real headcount often breaks the cap.
- **Correction:** the previous entry said the 45% error made every plan with levers at the tip look too small. For most of them the count was too high, because of the second error.
- Not changed: the reported stacking crew is still capped at the pool, so the few deck setters who come on top of a full lever crew are not shown.

Reproduce: `uv run pyramids phase5` and `uv run pytest tests/test_v410_lever_crews.py`. Not reviewed by another model or a human.

---

## 2026-12-23 — `v4.11`: Fixes From the First Review by a Non-Claude Model

Google Gemini reviewed `v4.10` ([review](ai-workflow/gemini-review-v4.10.md)). The decision on each finding was written before any plan was run with the fixes
([response](ai-workflow/gemini-review-v4.10-response.md)). The reasons are geometry, mechanics and consistency, not plan results.

| | Before | Now |
|---|---|---|
| Widths and channel spacing | Checked at 88% of the courses | At the last course each phase reaches |
| Ramp sides and walls | Sized for the ramp's top height | Sized for its height at the pyramid's base edge; checked against numerical integration |
| Granite-only ramp | Missing from the quarry, width and solid-ramp checks; 30% reused without being declared | In all checks, no reuse |
| Ramp over the quarry | Steep sides for every ramp | Sides of its own wall type |
| Wall of a ramp on the face | At least 12 m high | Ramp width x face slope |
| Ramp that feeds levers directly above it | Could be taken down for reuse | Stays |
| Rope friction at a bend | Loads the rope | Also loads the crew and its work |
| Heave-and-chock crews | Sized for sliding friction | Sized for static friction: 454 becomes 523 in the lever plan |
| Too few people for one lever lane | Full speed | Slower in proportion |
| Ropes for levers and water locks | Checked | Not checked, they do not haul by rope |

**Results (Khufu):**

| Plan | Years before | Years now | People now | Verdict |
|---|---:|---:|---:|---|
| Engineer | 16.7 | 16.6 | 16,032 | Conditional, unchanged |
| Traditionalist | 20.2 | 18.7 | 12,850 | Conditional, unchanged |
| Dreamer | 22.4 | 22.4 | 12,907 | Conditional, unchanged; see the swing below |
| Inheritor | 17.6 | 17.5 | 18,796 | Physically blocked, unchanged |
| Levers with a granite ramp | 41.5 | 41.6 | 32,991 | Over budget, unchanged |
| Hydro-roll tower | 20.6 | 20.8 | 24,544 | Conditional, unchanged |

- **Five baselines changed to physically blocked:** `04b`, `05b`, `09`, `11` and `12`. They run tracks or machines 4.4 to 13.5 m wide up to Course 210, which is 0.64 m wide.
  With levers above Course 170, 180, 190 or 200, `09` (elephants) and `11` (ancient high technology) are conditional again and the other three are over budget, as before.
  So the way these plans end is blocked, not their methods. The plan files are unchanged.
- **Open point.** While planning the fix we noted that machines outside the pyramid might deserve a condition instead of a failure, because they could overhang. We did not make that
  change: it would have loosened a limit after seeing which plans fail.
- **Cross-site templates changed.** Only template A finished with levers. B, C and D now do too, from the same course. This was done after seeing that nearly all monuments failed at the tip.
  Houdin's tunnel at Khafre's pyramid goes from conditional (26.7 years, 6% of shock runs) to over budget. No other cross-site verdict changed.
- **The Dreamer's swing does not work as drawn.** A platform that stays level turns on joints at both ends of its hangers; the plan's own calculation counted one. A separate integration
  of the motion stalls at 42.1 degrees with the plan's 190 N per person and at 20.0 degrees with 120 N; 45 is needed. It works from about 240 N, or with joint friction 0.1 instead of 0.2.
  The simulator does not calculate the motion, so the verdict stays conditional and does not show this.
- **Robustness (possible / possible without a new condition):** Engineer 94% / 72% (was 94% / 83%), Traditionalist 100% / 63% (100% / 60%), Dreamer 100% / 66% (100% / 74%).
  The second figure uses 100 draws, and removing one constant changed the random draws, so part of the change is noise.
- **Quarry:** the Traditionalist needs 2.63M m³ of stone instead of 2.90M, so it now fits the measured 2.76M. The Engineer is 3% over instead of 4%, still within the volume's uncertainty.
- **Correction:** we wrote that 9 of 210 courses have a step under half the block's depth. That depends on the assumed block shape: 15 for cubes, 140 for a square footprint, 175 for the code's
  default block width of 1.30 m.

Reproduce: `uv run pyramids phase5`, `uv run pyramids phase6`, `uv run python scripts/tip_finish_check.py`, `uv run python scripts/swing_two_joints.py` and
`uv run pytest tests/test_v411_gemini_review.py`. Gemini has not checked these fixes yet.

---

## 2026-12-23 — `v4.12`: Gaps Gemini Found in the `v4.11` Fixes

Gemini checked `v4.11` ([check](ai-workflow/gemini-review-v4.11.md)). It called the fixes for five findings right and for four incomplete, still disagreed on part of finding 2, and found an error in our lever-top helper. Decisions
were written before the plans were rerun ([response](ai-workflow/gemini-review-v4.11-response.md)).

| Gap | Now |
|---|---|
| Levers without a return lane ran at 42% speed | Full speed; levers send nothing back down. The lever-finished templates and tests of `v4.11` were too slow |
| Rope friction at a bend was missing for oxen, elephants and directly hauled novel machines | Charged: a team of 22 oxen becomes 38 round a wooden post |
| Granite ramp missed when it was a novel type or when the block ramp stood on another side; wetted even when dry | One function finds it for G1, G2 and G7; only wet surfaces are wetted |
| Ground pressure under loose ramps used the full height | Height at the base edge |
| Rope posts in a stone-walled ramp filled with loose stone passed silently | A condition |
| Two slopes for loose sides; rope thickness judged for levers | One slope; not judged |

**Results:** no verdict changed for any of the 38 plans. The Traditionalist gets a seventh condition: the rope posts of its south ramp stand in loose fill. All other figures of the five newest plans are the same.
Cross-site templates with a lever top are 0.6 to 2.2 years faster than in `v4.11`; Houdin's tunnel at Khafre stays over budget.

- **The Traditionalist's lower stone need (2.90M to 2.63M m³) has a price.** Its ramp is now cheaper as two stone walls with loose fill than as solid stone, and much of that fill comes from quarry waste.
  That is also why its rope posts lose their solid footing.
- **Block shape.** The 1.30 m block width is a default in the code, not site data. The block masses were generated from a square footprint, so 140 of 210 courses have a step under half the block's depth.
- **Still open, for the project owner:** whether levers on such steps should fail unless the plan declares staging, as ramps on the face must declare how they are held.

Reproduce: `uv run pyramids phase5`, `uv run pyramids phase6`, `uv run python scripts/tip_finish_check.py` and `uv run pytest tests/test_v412_gemini_check.py`. Not reviewed by another model or a human yet.

---

## 2026-12-23 — `v4.13` and `v4.14`: Last Error From the Gemini Reviews, and Staging for Levers

- **`v4.13`:** a novel granite machine that people pull directly now pays for rope friction round a post. No plan uses this combination and no result changed.
- **`v4.14`:** a lever phase with steps under half the block's depth fails unless the plan declares `step_staging`. Declared staging is a condition. The reason is consistency: a ramp on the sloping
  face already fails unless its seating is declared. Decisions were written first ([response](ai-workflow/gemini-review-v4.12-response.md)).

| Plan | Before | Now | With staging |
|---|---|---|---|
| Engineer / Traditionalist | Conditional | Conditional: none of their lever steps are that shallow | |
| Dreamer | Conditional | **Blocked**, 14 of 24 lever steps | Conditional |
| Levers with a granite ramp | Over budget | **Blocked**, 140 of 210 steps | Over budget; fits below 28 min per step |
| Hydro-roll tower | Conditional | **Blocked** | Conditional |
| `herodotus-isler-steelman`, `stealth-zero-trace`, `wind-treadwheel` (wildcards) | Over budget | **Blocked** | Over budget |

- **What this does not show.** The block footprint has no source, and staging is neither designed nor charged. A blocked plan here lacks a declared support; the method itself is not ruled out.
- **Checked for other sites:** the cross-site templates declare staging, so they still compare lifting methods.

Reproduce: `uv run pyramids phase5`, `uv run python scripts/lever_time_limits.py` and `uv run pytest tests/test_v414_step_staging.py`. Not reviewed by another model or a human yet.

---

## 2026-12-23 — `v4.15`: Two Errors Gemini Found in `v4.14`

Gemini found `v4.13` right and two errors in `v4.14` ([check](ai-workflow/gemini-review-v4.14.md), [response](ai-workflow/gemini-review-v4.14-response.md)).

- **The "ramps keyed to the face" what-if also assumed staging.** Experiment 10 therefore showed seating alone unblocking two plans. The assumptions are separate again; the experiment now assumes staging
  at every strength and says so.
- **Lever steps now use each course's own slope.** The steep lower part of the Bent Pyramid has 62 shallow steps that were missed.
- **Results:** no verdict, time or headcount changed for any of the 38 plans.
- **The two possible designs rest on assumed heights.** Courses 202 to 210 are lost, and the model makes them about 0.87 m high. With the 0.55 m of the courses just below, blocks would tip off the top
  steps of both the Engineer's and the Traditionalist's plan, and both would be blocked without staging. With staging they are not.

Reproduce: `uv run python scripts/thin_top_courses_check.py` and `uv run pytest tests/test_v414_step_staging.py`. Gemini then checked `v4.15` and found
no material error ([check](ai-workflow/gemini-review-v4.15.md)). No human has reviewed it.

---

## 2026-12-23 — Scaffolded Versions of the Two Possible Plans

The Engineer's and the Traditionalist's plans were possible only with the heights assumed for the lost top courses. Two new plans add timber cribs on the steps below each lever step. Nothing else in the plans changed, and
neither did the engine. The [design and limits](ai-workflow/staged-levers-design.md) were written before the calculation.

| Plan | Top courses | Platform | Timber | Extra time | Base / `P90` with it | Verdict |
|---|---|---:|---:|---:|---:|---|
| Engineer | assumed | 1.28 m | 116 m³ | 0.58 yr | 17.2 / 23.5 yr | Conditional |
| Engineer | thin | 1.30 m | 123 m³ | 0.61 yr | 17.3 / 23.7 yr | Conditional |
| Traditionalist | assumed | 1.28 m | 144 m³ | 0.72 yr | 19.4 / 24.6 yr | Conditional |
| Traditionalist | thin | 1.30 m | 155 m³ | 0.78 yr | 19.5 / 24.8 yr | Conditional |

- **What changes:** the two ramp designs no longer rest on the assumed heights. All their other conditions remain.
- **What is not shown:** the cribs' sideways stability, how they are tied to the face, and whether the Engineer's open channel cuts through steps the cribs need. Labour and timber shares have no source.
- **Loophole:** the staging rule accepts any text. These plans have a calculation behind the text; the rule does not require one.

Reproduce: `uv run python scripts/step_staging_design.py` and `uv run pytest tests/test_staged_levers.py`. Not reviewed by another model or a human yet.

---

## 2026-12-23 — The Finished Monument: Casing, Golden Tip and the Rest of the Complex

- **White casing:** well supported, and already counted except that its smoothing time (320 days) has no source.
- **Golden tip:** no evidence for Khufu; the known capstones of his dynasty are plain limestone. It would add about 8 kg of gold.
- **Neglected until now:** three queens' pyramids, G1-d, causeway, temple, court, wall and boat pits, 91,000 to 236,000 m³ or 4 to 11% of the pyramid's masonry.
- **Effect if done afterwards:** Engineer 17.2 to 18.3 years (`P90` 25.0), Traditionalist 19.4 to 20.6 (`P90` 26.2). With the largest estimate the Traditionalist reaches 27.3 and breaks its 27-year limit.
- **Method:** amounts and limit written first; separate calculation, engine unchanged ([details](finished-complex.md)).

Reproduce: `uv run python scripts/finished_complex.py`. Not reviewed by another model or a human yet.

---

## 2026-12-23 — Tunnels Under the Plateau

- **No evidence found for one connected network.** The followed tunnels mostly stop or become too narrow after a short distance. The extent of the cliff caves is open, and not all of the rock has been surveyed.
- **Digging one was possible:** Djoser's nearly 6 km of galleries are older than Khufu's pyramid.
- **Times:** Khufu's known works take about 6.4 years at one rock face. An imagined 2 km link takes at least 34 years from its two ends, or about 2 years with a shaft every 50 m.
- **Method:** separate calculation with the G8 rate, engine unchanged ([sources and limits](underground.md)).

Reproduce: `uv run python scripts/tunnel_link_times.py`. Not reviewed by another model or a human yet.
