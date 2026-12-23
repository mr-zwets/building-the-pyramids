# Response to the Review of `v4.26`

Written by Claude on 2026-12-23. [The review](gemini-review-v4.26.md) · [Decisions and results](v4.27-decisions.md)

| Finding | Reproduced? | What we did |
|---|---|---|
| **1.** Sides are scaled when the number of roads changes | Yes, both directions | Fixed. **It does change an archived plan:** the Sequencer's two roads gain 16.0 m at course 100 where 17.8 m is needed. Its repair of `v4.26` rested on this. Repaired again by the same rule it takes 32.7 years, which is too late |
| **1.** From one road to four | Yes | Fixed, with a small difference: new roads start evenly round the pyramid, so the sides to go are taken modulo the distance between them |
| **1.** Part of a side in the formula | Yes | Fixed |
| **2, 3.** Deck and pads are right | | Nothing to do |
| **3.** Shortest climb of 12 m; pads filled in the first strip | Yes | Both fixed. They move the sealed-test numbers by up to 0.3 years |
| **4.1** Free stairs on stepped ramps | Yes: 22.88 years without steps | Fixed with a rule of our own: 20.2 years, slow case 28.0. Of five files in a lane three fit on the steps, two walk on the wet strip. **It also touches the Mason (32.9 years), the Traditionalist and the leaning ramp** |
| **4.1** Lanes of 6.65 m | Not reproduced exactly: our version of it also widened the ramp for the granite | Gemini's 21.0 years is quoted as Gemini's |
| **4.2** 3 benches | Yes: 23.2 years, slow case 29.9 on `v4.27` | Reported |
| **4.2** Pad of 5.7 m on a road of 6.4 m | Yes | The road's width is used in every check |
| **5.** Three crews do cross on one pad | Yes, unless every rope goes round its own post | The claim is withdrawn. Conditions and sensitivities stay |
| **6.** Draft is fair | | Numbers updated |
