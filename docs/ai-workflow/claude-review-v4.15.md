# Four Claude Reviews of `v4.15`

Written on 2026-12-23. Four Claude agents worked separately, read-only, on commit `de10759`: mechanics, supply and schedule, breaking the simulator, and evidence. They did not open the reserved blind-test data. **Status: handled in `v4.16`; see [the response](claude-review-v4.15-response.md).** Unless marked "reproduced", a point is the reviewer's claim and still has to be checked.

## Must fix first

| # | Finding | Found by | Reported effect | Status |
|---|---|---|---|---|
| 1 | Quarry and lifting are compared as project totals (`simulator.py:335`, `:404`, shock runs). Low courses wait for stone, high courses for the ramp, so the delays add up | mechanics, supply | Engineer 16.6 to about 21–22 yr; Traditionalist 18.7 to about 22–23; `P90` near or over 27 | Reproduced |
| 2 | Quarry rate 0.35 m³ per worker-day looks high; a copper-tool trial ([Burgos and Laroze 2020](https://hal.science/hal-02555867/document)) suggests about 0.13. The limit on workers per metre of face may be too strict | evidence | Changes both plans' verdicts; the two partly cancel | To check together |
| 3 | Empty sledges coming down take no time or room at corners | mechanics | Up to +7 yr | To check |
| 4 | Stacking crews leave out the haulers' own climb | mechanics, supply, breaker | Engineer may exceed 18,000 people at the full lifting pace | To check after 1 |
| 5 | An absurd plan passes: `buoyancy` hauling on dry ramps, granite with no route, free turning pads of any size, lanes narrower than a block | breaker | Clean `PASS` | To check |

## Also reported

- Sledge length is 3.0 m in one rule and 2.2 m in another. With 3.0 m the Engineer takes 23.0 yr.
- Splitting a lever phase makes the lower crews vanish. Reused phase names hide a failure. Phase order in the file changes the time.
- One ground ramp written as two phases is charged twice (too harsh).
- Peak headcount adds peaks from different times. 100 shock runs are too few; use at least 10,000.
- Granite crews leave out the surge factor the documents mention. Beam masses do not match beam sizes.
- The 2D queue check gets its arrivals from the main model, so it cannot confirm it independently.
- Elephants are counted for one team only. Worldview labour is not compared. Some inputs are ignored.
- Finishing the rest of the complex "alongside" also uses quarry time.

## Claims and evidence

- The final real-case test says little about the two plans. One case (D1) used a source read earlier, so it was not blind.
- "94 and 100% of draws" kept the quarry rate, friction, pull and rope strength fixed.
- A ramp that leans on the pyramid but stands on the ground (Lehner, Stadelmann) is not among the plans.
- README has stale figures. The 22 million m³ straight ramp depends on our slope and fill.

## Checks to do before the blind test

Copper-tool quarrying (Burgos and Laroze), NOVA's small pyramid, the Red Pyramid run forward, a six-ton lever trial, and the Eupalinos tunnel.
