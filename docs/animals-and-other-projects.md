# Animals, and How Khufu's Pyramid Compares With Other Projects

Written on 2026-12-23 for the illustrated page. Most sources are secondary; search summaries that were not read in full are marked (s).

## Animals

A 2.5 t block on the Engineer's 11.5% ramp needs about 60 people, 11 oxen or 3 elephants, with the central values in `evidence/primitives.yaml`.

| Animal | Around 2560 BCE | Best use |
|---|---|---|
| Donkey | [In Egypt since the fourth millennium BCE](https://en.wikipedia.org/wiki/Donkey) | Carrying water, food and mortar |
| Ox | Plentiful at [Giza](https://aeraweb.org/animal-bones-and-the-silo-building-complex/), known there as food and offerings. Hauling quarry stone is [recorded about 1,000 years later](https://yare.org/essays/Reunification.htm) (s) | Long, gentle roads |
| Elephant | No sign found of tame ones before [the Ptolemies](https://en.wikipedia.org/wiki/North_African_elephant). When wild ones left Egypt was not established | Heavy pulls, at about 200 kg of fodder a day |
| Camel | Tamed [about 4,000 years ago](https://en.wikipedia.org/wiki/Dromedary) in Arabia; older finds in Egypt are disputed (s) | None here |
| Horse | Usually dated to about 1700 to 1550 BCE (s) | None here |

**Oxen on the lower ramp** (`scripts/oxen_on_the_lower_ramp.py`):

| Plan | People only | 200 oxen | 1,000 oxen | 3,000 oxen |
|---|---:|---:|---:|---:|
| Engineer | 13,762 people, 34.8 yr | 12,217, 34.8 yr | 12,261, 34.5 yr | 13,407, 34.5 yr |
| Traditionalist | 11,884 people, 27.7 yr | Blocked | 11,763, 27.7 yr | 12,908, 27.7 yr |

The Traditionalist's stepped ramp does not suit oxen: 47 per block, and they cannot use its stairs. On the lower ramp the quarry sets the pace, so animals save the Engineer some people and almost no time, and the Traditionalist nothing (`v4.27`). The Engineer's road also overlaps itself near the top, with or without animals.

## Other projects

| Project | Known from | Figures |
|---|---|---|
| [Red Pyramid](https://en.wikipedia.org/wiki/Red_Pyramid) | Dates on its blocks | 1.694M m³ in about 17 years, or 10 to 11: 100,000 to 161,000 m³ a year |
| Khufu, our two designs | This model | 2.593M m³ in 35.5 and 28.0 years (`v4.29`): 73,000 and 93,000 m³ a year |
| [Baths of Caracalla](https://bmcr.brynmawr.edu/1998/1998.11.41) | Modern estimate (DeLaine) | 7,200 people plus 1,800 with ox teams, 13,100 at the peak, about 4 years |
| [Beaumaris Castle](https://en.wikipedia.org/wiki/Beaumaris_Castle) | Wage accounts | 1,800 workmen, 450 masons and 375 quarriers in summer 1295 |
| [Vale Royal Abbey](https://en.wikipedia.org/wiki/Vale_Royal_Abbey) | Wage accounts | 135 people in an average month |
| [Salisbury Cathedral](https://en.wikipedia.org/wiki/Salisbury_Cathedral) | Not stated | 70,000 tons of stone in 38 years |

- **The Red Pyramid is the closest comparison:** same people, same method, a generation earlier. Our two first designs lay stone more slowly than its dates suggest. Run through the engine itself, the Red Pyramid takes 13 years with 17,300 people, or 17 with 12,200, so the engine is not too slow everywhere ([result](ai-workflow/red-pyramid-test-rules.md)).
- **Most of Khufu's pyramid is ordinary stacking.** Only the 43 granite beams are megalithic.

## The swings

The Dreamer's timber swings are an invention of an AI agent, not a historical theory. They moved from the page's possible designs to its rejected ideas, because friction probably stops them short of the height they need.
