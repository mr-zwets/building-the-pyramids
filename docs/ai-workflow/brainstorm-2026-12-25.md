# Free brainstorm with Astra 6.3, 2026-12-25

Astra got the text of the illustrated page, two pictures and a summary of what the model says, not the simulator. The question: how else could it have been done, which published theories are missing, and what is worth doing next? The ideas are Astra's; the checks are ours.

| Idea | Our check | Decision |
|---|---|---|
| **Quarry levels must be earned.** The model may give extra levels too cheaply | **Right.** All levels are open on day one, without cost | Tested, see below. In the engine since [`v4.29`](v4.29-decisions.md) |
| **Where does the last year go?** Show time against stone | In the repaired steep ramp the top 5.8% of the stone, above 90 m, takes 5.5 of 17.7 years of laying. The lowest half takes 4.5 | Drawn on the page |
| **Granite nursery.** The beams lie on the pyramid from the start and rise with it | Passes rough sums, see below | On the page as an idea not ruled out |
| **A sledge that never turns.** Square, flat, pulled sideways by a second crew at the corner | Astra's 41 people for 2.5 t at friction 0.2 is correct. Sideways friction is unknown | Added to the field test |
| **Relay gangs** with 30 m of road each | Plausible. It moves the walk back, it does not remove it | Not tested: the engine has no hand-overs |
| **Sledges slide home** down the face | The people still walk down, and they set the gap on the road | Not pursued |
| **Eat the ramp:** the ramp as an ordered stockpile | The engine already credits reuse, and forbids using a ramp that is still needed | Nothing new to test |
| **A very ordinary top** of stones that two people carry | Conflicts with the building: the highest surviving courses, near 138 m, still hold blocks of about 1.1 t in our course table. Above them lie only about 440 m³ | Dropped |

## Quarry levels that open one by one

`uv run python scripts/quarry_levels_opening.py`. Only the time at which stone is ready changes. The gap between two levels is not known. For a terrace 15 m wide and 5 m deep along the 900 m face, one level's crew needs very roughly a year.

| Years between levels | 0 (engine) | 0.5 | 1 | 2 |
|---|---:|---:|---:|---:|
| One steep ramp (5 levels) | 20.9 | 20.9 | 21.1 | 22.6 |
| One rubble ramp (5) | 22.1 | 22.9 | **23.8** | 25.6 |
| Leaning ramp (3) | 25.5 | 25.9 | 26.3 | 27.0 |
| Ledge ramps (2) | 27.7 | 27.9 | 28.1 | 28.4 |

The rubble ramp suffers most: at one year it is in time in 48% of the runs instead of 71%. The order of the plans does not change. **This is a known error in favour of plans with many levels.** A rule needs a sourced figure for opening a level first.

## Granite that rises with the building

`uv run python scripts/granite_rises_with_the_building.py`. A hand calculation with guessed inputs, not a simulation.

- A beam of 70 t on 8 levers of 10 to 1 needs about 138 people. **Corrected the same day:** that assumed perfect levers and a harder push. By the engine's rules a beam of 60 t needs 242. The packing carries about 0.5 MPa, far below the strength of limestone.
- With bites of 5 cm a beam rises 61 m in 1,220 bites. All 43 beams together need about 20 to 30 bites a day over six years.
- Laid out with room to work they cover about 2,400 m². The deck at 61 m has about 18,000. Astra expected storage to be the limit. It is not.
- **What could kill it:** ~~uneven lifting bends the beam~~. **Corrected the same day:** a beam held only at its ends bends to about 1 MPa, against 10 to 25 for granite. The open danger is slipping off the packing. Nobody has worked out how stones go in under a raised beam, or how the finished rooms and their roof fit round it.
- **Why it matters:** it would remove the granite from every ramp and corner. That is what blocks our edge ramp today.
- We found no publication with exactly this idea. Raising heavy stone with levers and packing is old and well known.

## Published theories, checked

| Theory | Source read | On the page |
|---|---|---|
| Rolling blocks: West, Gallagher, Waters 2014; Parry's full-scale test | [The paper](https://arxiv.org/pdf/1408.3603). Its abstract says an effective friction of 0.2, its conclusion 0.30 ± 0.05. Parry's crews took 2.5 t up 1 in 4 over 15 m with 14 people, more often 20 | Yes, [tested in `v4.29`](v4.29-decisions.md): too slow on a ramp |
| Two stars above each other: Spence 2000 | [Nell and Ruggles](https://arxiv.org/pdf/1302.5622) give 2467 BC ± 5 and Belmonte's other pair. [Rawlins and Pickering](https://www.nature.com/articles/35089138) seen through a search summary only | Yes |
| Khufu planned two pyramids: Magli | [The paper](https://arxiv.org/abs/1401.0508) | Yes, minority view |
| An iron-covered throne in the void: Magli 2017 | [Abstract](https://arxiv.org/abs/1711.04617) | No. The author calls it tentative, and nothing measured points to it |
