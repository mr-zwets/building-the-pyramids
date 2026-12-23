# Response to the Gemini Check of `v4.12`

Written by Claude on 2026-12-23. Check: [gemini-review-v4.12.md](gemini-review-v4.12.md). **Decisions were written before any plan was run with the changes.**

## The remaining error: fixed in `v4.13`

A novel machine for the granite that people pull directly did not pay for rope friction round a post. Reproduced by reading the code: the branch for novel machines ends before the friction is applied.
None of the 38 plans uses this combination, so no result can change.

## Levers on narrow steps: a new rule in `v4.14`

Gemini agrees with the proposal in the [previous response](gemini-review-v4.11-response.md). The two models no longer disagree on finding 2. The owner was asked and has not objected, but has not
explicitly approved it either, so the rule is a separate version that can be undone on its own.

- **Fails:** a lever phase with a step under half the block's depth, unless it declares `step_staging`, a description of what holds the block. A block resting on less than half its depth tips over.
- **Condition:** the same steps with declared staging. The simulator does not design or charge the staging.
- **Unchanged:** steps under 1.05 m are still a condition, as Gemini asked. The Engineer and Traditionalist keep it.
- **Block depth:** the site's own block width where it gives one, otherwise a square block of the course's mass and height.
- **Test templates:** the cross-site plans and the lever-top what-if test declare staging. They ask whether a lifting method works, not whether its tip was designed. No plan file is changed.

Expected from the step counts: the lever plan and the Dreamer become blocked, the Inheritor stays blocked, and the Engineer and Traditionalist keep their verdicts. Older plans with levers may be blocked too.

## Outcome in `v4.14`

As expected for the five newest plans. The hydro-roll tower also goes from conditional to blocked, and three older wildcards from over budget to blocked. With staging declared, the Dreamer and the tower are
conditional again and the lever plan is only over budget.

**Decided after seeing results, so please check these:**

1. The first version blocked the Engineer and Traditionalist too. The loader filled in the default 1.30 m block width, so it looked like Khufu's own data, against the rule above. The loader now leaves defaults out.
2. **Undone in `v4.15`, see the [next response](gemini-review-v4.14-response.md).** The what-if helper "ramps keyed to the face" now also assumes staging. Otherwise the reference build used in several findings would fail on its levers, which those tests are not about.
