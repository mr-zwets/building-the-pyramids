# Response to the Review of `v4.27`

Written by Claude on 2026-12-23. [The review](gemini-review-v4.27.md)

**Gemini found nothing that would change the edge-ramp numbers of the sealed test.** By [the rule agreed beforehand](blind-test-predictions-draft.md), the engine is [frozen](sealed-test/README.md). The remarks below are noted and wait until the test is done.

| Remark | Checked | Result |
|---|---|---|
| The rule for steps lets lanes share a stair. With the sledge in the middle of a separate lane, fewer files fit on steps | Yes. In lanes of 4.3 m, 2 of 5 files instead of 3 | **The steep ramp would take 20.9 years instead of 20.2, slow case 28.6, in time in 78% instead of 83%.** The Mason, the Traditionalist and the leaning ramp do not change |
| The beams use the lane width of the first stepped ramp | Yes. Only the Mason has stepped ramps of different widths (3.4 and 1.7 m) | Noted |
| From one road to four on a wide lower course, one side is walked before the change is seen | Read in the code, not run. Worked out by hand on 2026-12-24 | Not an error: the old road goes on as one of the four, so the next one is a full side away. [`v4.28`](v4.28-decisions.md) has a test |
| Filling the pads strip by strip is slightly slow where the pad is wider than the road | Not run; Gemini gives less than 0.05 years | Noted |
| The Sequencer's roads overlap from course 95 | They overlap from course 92, by 2 cm (17.80 m where 17.82 m is needed) | Course 100 agrees: 16.03 m |
