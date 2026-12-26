# Building the Pyramids

How could people without iron, pulleys or engines have raised the Great Pyramid? Many ideas exist, and
most are argued in words. This project turns them into plans with numbers and puts every plan through
the same physics and logistics checks: ramp volume, rope strength, room to turn corners, pulling
force, quarry output, food, fuel, timber and time.

It does **not** show how the pyramid was built. It shows which ideas fit the physics under stated
assumptions, and what each one would have cost.

## Four ways to raise the stone

![Side views of four ways to raise the Great Pyramid's stone](docs/images/method-families.svg)

| | How it works | Time | People on site | Temporary ramp | What stops it today |
|---|---|---:|---:|---:|---|
| **1. Ramp outside** | A straight ramp for the lowest third, then a ramp wrapping around the outside, then levers at the tip | ~30 yr | ~13,500 | 0.63M m³ | The wrapping ramp would slide off the sloping face unless its stones are keyed into it |
| **2. Ramp inside** (Houdin) | A lower ramp, then a spiral tunnel just behind the faces; a counterweight in the Grand Gallery lifts the granite | ~44 yr, two shifts | ~15,400 | 0.28M m³ | One narrow tunnel is too slow: over the 27-year limit |
| **3. Ramp in the edge** (Rosell Roig) | Four sloping channels left open in the outer layers and filled in at the end | ~24 yr | ~11,600 | 0.01M m³ | Our two-way channels are too wide: they run into each other near the top. [Repaired](plans/agent-runs/2026-12-25-rosell-roig-edge-ramp-repaired/trace.md) with one narrow lane there it takes 36 years, with four narrow lanes for as long as they fit 27. The granite beams still cannot turn. [Raising them with the building](plans/agent-runs/2026-12-25-edge-ramp-rising-granite/trace.md) solves that, but takes 41 years |
| **4. Human counterweights** (AI design) | Teams riding sledges down the steep face pull loaded sledges up | ~21 yr | ~27,100 | 0.55M m³ | Its upper channels overlap too, and it exceeds its own 25,000-person limit. [Repaired](plans/agent-runs/2026-12-25-human-counterweights-repaired/trace.md) in the same way it takes 30 years or 24, still with too many people |

None of these four plans works as drawn. They were drawn before a review in December 2026 corrected the simulator, and
they have not been redesigned.

## Tested on real jobs: right order of size for crews, unreliable for time

On 22 December 2026 we collected 24 measured hauling and building jobs; the simulator can express 21. We used 16 for practice, of which 3 led to changed numbers, and kept 8 aside for one
final test, with the predictions written down first. Seven of the 8 could be scored, and one of those was not blind, because its source had been read earlier. **On the final test it scored 6 hits and 9 misses; 5 predictions were too vague to count.**

- **It says little about the two designs below:** no case has long ramps, bends or years of work.
- **Crew sizes** showed no overall lean, but single cases were off by up to four times.
- **Times and speeds** were mostly wrong, in both directions. Read every building time below as a rough sketch.
- **A sealed test failed too:** against another computer model of an edge ramp, our times were 13 to 28% longer. That failed [a test fixed beforehand](docs/ai-workflow/sealed-test/results.md). We also cannot say how the pace on such a ramp changes with height.
- **What would help most is a field test:** one sledge, one slope, one corner and a stopwatch. [Here is a plan](docs/field-test.md) that a university or volunteers could follow.

All cases, misses included: [docs/real-cases.md](docs/real-cases.md).

## Newer designs: the time is tight

On 22 December 2026 four AI agents each designed a new plan. Reviews then kept finding errors in the simulator. The latest engine (`v4.30`) builds the courses in order,
so stone that is cut late can no longer be used early, and opens the levels of the quarry one after another. That made both ramp designs much slower than first reported:

| Design | How it works | Time (slow case) | People | Result |
|---|---|---:|---:|---|
| **Ramp, then one open channel** | A straight stone ramp to 65 m carries blocks and granite; one channel left open in the outer layers carries the rest; levers at the tip | 35.4 yr (44) | ~13,800 | Blocked as drawn: near the top its open road cuts into itself (`v4.26`). It is also far too slow, because one sledge team at a time can turn in its corners. If two could, it would take about 28 years. [Repaired](plans/agent-runs/2026-12-25-engineer-long-channel-repaired/trace.md): 36 years (46) |
| **Steep ramp, then ledge ramps** | A steep stone ramp to 65 m, then narrow ramps on the faces; no pulleys or counterweights | 28 yr (35) | ~11,900 | Just too slow, before 0.7 years for the scaffolding are added. The stone for its own ramp now takes up room on that ramp, which costs 0.6 years. The face ramps must be fixed to the pyramid with a strength of 31 kPa, which nobody has measured. On the hairpins levers must finish each turn |
| **Timber swings** (invented) | Teams swing each block up from landing to landing on large timber frames; almost no ramp | 26 yr (31) | ~12,300 | Blocked as drawn: no scaffolding for its levers, and the swings probably stall at 42 of the 45 degrees they need |

The fourth reused the stone of its lower ramp while it still needed that ramp, so it is impossible as drawn. None of these plans has been redesigned since.

**On 23 December four more agents designed plans on `v4.20`.** Their work led to 22 fixes in the simulator (`v4.21`), and two reviews by Gemini to more (`v4.22`, `v4.23`). These are their plans on the fixed engine. **The first two are shown repaired:** as drawn, their open road cuts into itself near the top. By one fixed rule the road there became a single narrow lane ([why and how](docs/ai-workflow/v4.26-decisions.md)):

| Design | How it works | Time (slow case) | People | Result |
|---|---|---:|---:|---|
| **One steep ramp** ([repaired](plans/agent-runs/2026-12-23-engineer-one-steep-ramp-repaired/trace.md)) | A 22.75% stepped stone ramp to 101 m carries almost everything; one channel in the edge; levers at the tip | **21 yr (29)** | ~17,800 | **The fastest possible plan so far with only simple means.** Possible under 10 conditions, in time in 78% of runs with setbacks. Nearly two years slower than first reported: part of each crew walks on the wet strip under the sledge, not on the steps (`v4.27`, `v4.28`). A 101 m dry-stone ramp has never been shown to stand. The time rests on a guess: if crews walking back with empty sledges keep 25 m apart instead of 10, it takes about 26 years |
| **Roads of missing stone** ([repaired](plans/agent-runs/2026-12-23-sequencer-road-of-missing-stone-repaired/trace.md)) | Two 14 m wide roads are left open in the pyramid itself, higher up one, and filled at the end; almost no ramp | 34 yr (45) | ~15,200 | **Too slow since `v4.27`.** Our first repair rested on an error in the engine. Repaired again by the same rule, its last road is one long narrow lane. A plan designed anew might do better. Up to three sledges must turn at once, and no filled roads have been found |
| **Two stone ramps on the ground** | Strictly attested methods only: two solid stone ramps on the south side, then levers | 33 yr (41) | ~12,200 | Too slow for its 27 years: its levers can work only on the side where blocks arrive |
| **Ox-hide air cushions** (invented) | People lift blocks step by step on inflated hides | 18 yr (22) | ~21,600 | Possible under 16 conditions, because the motion of the cushions is not simulated and the steps support too little of each block. No trace of such cushions is known |

**A ramp that leans on the pyramid but stands on the ground** (an idea ascribed to Stadelmann, sizes ours) was added in `v4.24`. It stays up without a joint with the face, but takes over a million m³ of rubble and saves no time: 26 years (slow case 33). Without the leaning ramp it takes the same time. Its open road needed the same repair. It is possible under 18 conditions ([plan](plans/agent-runs/2026-12-23-leaning-rubble-ramp-repaired/trace.md)).

**A third round, on `v4.24`,** gave four more plans and led to 17 more fixes (`v4.25`):

- **As few open questions as possible:** a wide ramp of rubble and clay to 65 m, then one open channel, then levers for the last 683 blocks. As drawn its road overlaps too. Repaired: **23.4 years (slow case 31), about 19,200 people, 11 conditions,** in time in 52% of runs with setbacks ([plan](plans/agent-runs/2026-12-23-minimalist-one-rubble-ramp-repaired/trace.md)). Its weak spot is the 2 minutes per turn at a bend, which nobody has measured: with 4 it takes 32 years.
- **Ropes over the edges, pulled by oxen** (invented): blocked as drawn, because it needs more oxen than it keeps ([plan](plans/agent-runs/2026-12-23-dreamer-ropes-over-the-edge/trace.md)).
- **The Red Pyramid run forward:** a stone ramp builds it in 15 years with 16,700 people, or 18 years with 12,100. Marks on its blocks are read as about 17 years, or 10 to 11. So the dates are possible in the engine. That does not confirm it, because nobody knows the workforce or the quarry ([rules and result](docs/ai-workflow/red-pyramid-test-rules.md)).

**Two ideas from a brainstorm, tested on 25 December (`v4.29`):**

- **Rolling the blocks** up the steep ramp, with quarter circles of wood strapped round them: [64 years instead of 21](plans/agent-runs/2026-12-25-steep-ramp-rolling-blocks/trace.md). The crews are less than half as large, but the rope over the top makes them walk twice as far, and they must stop every 15 m. With an endless rope, which nobody has tried, 26 years.
- **Raising the granite with the building:** [40 years instead of 36](plans/agent-runs/2026-12-25-edge-ramp-rising-granite/trace.md) in the edge ramp. The corners no longer block it, but all beams must be ready before the first course, which costs five years. With a [low ramp to 20 m](plans/agent-runs/2026-12-25-edge-ramp-granite-from-20m/trace.md) that wait disappears: 35.5 years.

**Two designs that came out of a second round** ([decisions](docs/ai-workflow/brainstorm-2-decisions.md)):

- **Two roads at the head of the steep ramp:** [19.8 years instead of 20.8](plans/agent-runs/2026-12-25-steep-ramp-two-roads/trace.md), in time in 90% of runs. Where the ramp ends, one road lets through only a third of the blocks.
- **The first edge ramp that nothing in the model rules out:** [26.6 years](plans/agent-runs/2026-12-25-edge-ramp-low-ramp-four-lanes/trace.md) with a low ramp, rising granite and four narrow lanes. It has 25 open conditions, is in time in only 9% of runs, and was designed after seeing the results of its parts.

**27 years is itself an estimate.** Khufu's reign is usually put at about 23 to 29 years; a few readings give 32 to 46. The second design is done in time in 2% of runs with setbacks for 27 years, 30% for 30 and 86% for 34.
The first reaches 2% at 34 years and 53% at 40 ([details](docs/sites/giza-khufu.md)).

**This does not show that ramps could not do it.** The time hangs on numbers nobody knows well:

- **How fast people cut stone with copper tools.** Two trials exist. Between 0.13 and 0.35 m³ per person per day, the second design takes 36 to 21 years.
- **How long a turn takes.** We assume 2 minutes per right angle, without a source. Published guesses run from half a minute to 4 minutes.

When our own engineering assumptions vary together, the second design stays possible in 42% of the draws. The first is blocked. Quarry speed, friction, pull and rope strength are kept fixed in that test.

**The white casing is included; the rest of the complex is not.** The queens' pyramids, causeway, temple, court and wall add about two more years. A golden tip hardly matters,
and there is no evidence that Khufu's had one. See [the finished monument](docs/finished-complex.md).

**"Possible" is a weak claim.** A plan fails if something in it cannot work in our model, or if it breaks its own limits on time or people. A few rules that still lack a source can also fail a plan.
Other limits without a source are listed as conditions.

## What stands out

1. **Each method has its own weak spot.** For the outside ramp it is how the ramp grips the face, for the
   tunnel it is speed, and for the edge channels it is space near the top. The newer designs avoid or
   answer these: one channel instead of four, or narrow ramps with a declared joint.
2. **Most of the work is low down.** About 65% of the volume lies below 43 m, less than a third of the
   height. The hard part is the granite: 43 beams of roughly 25 to 70 tonnes, set 49 to 62 m up.
3. **Beyond a point, extra workers do not help.** In the two ramp designs above, going past 20,000 people saves no
   time: only so many fit along the rock and on the ramps. More rock faces do help.
4. **A canal open all year barely helps.** More than 95% of the stone came from Giza itself.
5. **The rope matters, and it is uncertain.** The thickest Egyptian rope we can date is given as 6.4 or
   about 8 cm, and it is some 2,000 years younger than the pyramid. Ropes of 16 cm are described too, but we
   found no date for them. At 6.5 cm the Grand Gallery counterweights lack
   strength; at 8 cm they hold. Plans with thicker ropes are labelled as unattested.
6. **AI reviews can tilt the result.** One AI review round added nine rules without sources that mostly
   blocked unconventional plans, probably because those plans were the ones being audited. Several of the
   rules may still be right.

![Share of the pyramid's volume by height](docs/images/stone-by-height.svg)

Details, numbers and caveats: **[docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md)**.

## How far to trust it

- Most engine constants are still judgements without a source
  ([contested-constants.md](docs/contested-constants.md)).
- AI agents wrote the plans, the engine and the reviews. Claude wrote the engine; Gemini reviewed `v4.10` to `v4.29`, and four other Claude agents reviewed `v4.15`. Both kept finding errors; the review of `v4.24` was the first without a material one. In `v4.25` and `v4.26` it found two each. They are fixed in `v4.27`. Gemini found only small points in it, which `v4.28` settles; nobody has reviewed `v4.28` or `v4.29` yet. No engineer has checked it yet. If you are one, the
  [engine review package](docs/engine-review-package.md) takes 30 to 60 minutes.
- The checks are simplified formulas, not a full structural simulation.

## Try it

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest                 # tests
uv run pyramids phase4        # compare 16 Khufu plans
uv run pyramids phase6        # other monuments, from Djoser to Baalbek
uv run pyramids eval plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml --micro-des --shocks 10000
```

To test your own idea, copy a file from `plans/baselines/`, change it and run `pyramids eval` on it.
Misspelled settings are rejected, and `eval` checks the supply side unless you add `--no-supply`.
Unusual ideas are welcome if they come with physical numbers.

## Find your way

| If you want | Read |
|---|---|
| Results and caveats | [key-insights-and-caveats.md](docs/key-insights-and-caveats.md) |
| Every theory, described neutrally | [theories.md](docs/theories.md) |
| The physics and its limits | [physical-model.md](docs/physical-model.md) |
| How AI agents built and audited this | [methodology.md](docs/methodology.md) |
| All documents, commands and status | [overview.md](docs/overview.md) |
| Rules for contributors and AI agents | [AGENTS.md](AGENTS.md) |
