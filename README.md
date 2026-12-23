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
| **1. Ramp outside** | A straight ramp for the lowest third, then a ramp wrapping around the outside, then levers at the tip | ~19 yr | ~18,100 | 0.60M m³ | The wrapping ramp would slide off the sloping face unless its stones are keyed into it |
| **2. Ramp inside** (Houdin) | A lower ramp, then a spiral tunnel just behind the faces; a counterweight in the Grand Gallery lifts the granite | ~32 yr, two shifts | ~18,400 | 0.29M m³ | One narrow tunnel is too slow: over the 27-year limit |
| **3. Ramp in the edge** (Rosell Roig) | Four sloping channels left open in the outer layers and filled in at the end | ~17 yr | ~10,800 | 0.01M m³ | Our two-way channels are too wide: they run into each other near the top |
| **4. Human counterweights** (AI design) | Teams riding sledges down the steep face pull loaded sledges up | ~15 yr | ~32,000 | 0.53M m³ | Its upper channels overlap too, and it exceeds its own 25,000-person limit |

None of these four plans works as drawn. They were drawn before a review in December 2026 corrected the simulator, and
they have not been redesigned.

## Tested on real jobs: right order of size for crews, unreliable for time

On 22 December 2026 we compared the simulator with 24 measured hauling and building jobs. We corrected it on 16 of them and kept 8 aside for one
final test, with the predictions written down first. **On the final test it scored 6 hits and 9 misses; 5 predictions were too vague to count.**

- **Crew sizes** showed no overall lean, but single cases were off by up to four times.
- **Times and speeds** were mostly wrong, in both directions. Read every building time below as a rough sketch.

All cases, misses included: [docs/real-cases.md](docs/real-cases.md).

## Two newer designs that may be possible, and one that needs a fix

On 22 December 2026 four AI agents each designed a new plan. Their reports exposed gaps in the simulator.
We fixed those and ran the same plans again, unchanged. The two ramp designs are possible **if** the conditions listed hold. The timber swings
are blocked as drawn, because their levers at the tip have no scaffolding:

| Design | How it works | Time (slow case) | People | Only if |
|---|---|---:|---:|---|
| **Ramp, then one open channel** | A straight stone ramp to 65 m carries blocks and granite; one channel left open in the outer layers carries the rest; levers at the tip | 17 yr (23) | ~16,000 | The 65 m ramp of cut stone holds as one block, and levers can work from 0.54 m steps near the top on scaffolding (simple version designed, below). Crews must also get round the bends in the channel (below) |
| **Steep ramp, then ledge ramps** | A steep stone ramp to 65 m, then narrow ramps on the faces; no pulleys or counterweights | 19 yr (24) | ~12,900 | The face ramps can be fixed to the pyramid with a strength of 31 kPa. No such joint is known at Giza, and nobody has measured one. On the hairpins, pulling a block round a post takes about 196 people where 86 fit, so levers must finish each turn. Levers near the top, as above |
| **Timber swings** (invented) | Teams swing each block up from landing to landing on large timber frames; almost no ramp | 22 yr (28) | ~12,900 | Its levers at the tip get scaffolding, and the swings get stronger: as drawn they probably stall at 42 of the 45 degrees they need. Nobody has built one. Two crews also need more room than we allow. Set in a wet climate around 4500 BCE, some 2,000 years before Khufu, to have enough wood. Nothing like it has been found |

**The time a turn takes decides the ramp plans, and nobody has measured it.** We assume 2 minutes per right angle, which has no source. Published guesses run from half a
minute to 4 minutes. At 4 minutes the first design takes 22 years instead of 17, and above about 5½ it breaks its 27-year limit. The second design holds until about 6½.
The crew is also longer than the turning space, so it has to pull round a post, which needs extra people we do not count, or finish the turn with levers.

Both ramp designs as first drawn also rest on heights we assumed for the lost top courses. We therefore added versions with timber scaffolding for the levers.
They stay possible even if those courses were as thin as the ones below them. The scaffolding takes about 120 to 160 m³ of timber and at most 0.8 years, on top of the times above.

**The white casing is included; the rest of the complex is not.** Adding the queens' pyramids, causeway, temple, court and wall takes about one more year, or about 1,000 more people. A golden tip hardly matters,
and there is no evidence that Khufu's had one. See [the finished monument](docs/finished-complex.md).

The fourth reused the stone of its lower ramp while it still needed that ramp, so it stays impossible as drawn.

Excavators found rubble and clay ramps, not cut stone. With those, the ramps grow two to three times larger. The two ramp designs stay
possible in the model at every strength tried, but some conditions change, such as the grip of rope posts in loose fill.

**What changed in the simulator.** Only impossible things now fail a plan. Limits we chose ourselves became conditions, so "possible" is a weaker
claim than the "pass" shown here before. When our own engineering assumptions vary together, the two ramp designs stay possible in 94 and 100% of the draws.
In 72% and 63% they do so without picking up a new condition. One person's all-day pull went down from 190 to 120 N, the median of nine
published values.

## What stands out

1. **Each method has its own weak spot.** For the outside ramp it is how the ramp grips the face, for the
   tunnel it is speed, and for the edge channels it is space near the top. The designs that pass avoid or
   answer these: one channel instead of four, or narrow ramps with a declared joint.
2. **Most of the work is low down.** About 65% of the volume lies below 43 m, less than a third of the
   height. The hard part is the granite: 43 beams of roughly 25 to 70 tonnes, set 49 to 62 m up.
3. **Beyond a point, extra workers do not help.** In the two ramp designs above, going past 20,000 people saves no
   time, because the quarry sets the pace. That rests on how many workers fit along the rock, which has no source yet.
4. **A canal open all year barely helps.** More than 95% of the stone came from Giza itself.
5. **The rope matters, and it is uncertain.** The thickest Egyptian rope reported is given as 6.4 or about
   8 cm, and it is some 2,000 years younger than the pyramid. At 6.5 cm the Grand Gallery counterweights lack
   strength; at 8 cm they hold. Plans with thicker ropes are labelled as unattested.
6. **AI reviews can tilt the result.** One AI review round added nine rules without sources that mostly
   blocked unconventional plans, probably because those plans were the ones being audited. Several of the
   rules may still be right.

![Share of the pyramid's volume by height](docs/images/stone-by-height.svg)

Details, numbers and caveats: **[docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md)**.

## How far to trust it

- Most engine constants are still judgements without a source
  ([contested-constants.md](docs/contested-constants.md)).
- AI agents, all of them Claude models in the latest rounds, wrote the plans, the engine and the reviews. No engineer has checked it yet. If you are one, the
  [engine review package](docs/engine-review-package.md) takes 30 to 60 minutes.
- The checks are simplified formulas, not a full structural simulation.

## Try it

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest                 # tests
uv run pyramids phase4        # compare 16 Khufu plans
uv run pyramids phase6        # other monuments, from Djoser to Baalbek
uv run pyramids eval plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml --micro-des --shocks 100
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
