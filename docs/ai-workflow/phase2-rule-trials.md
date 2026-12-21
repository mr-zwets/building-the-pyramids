# Phase 2 — Blinded Rule Trials (AI-only workflow)

Status: **issued 2026-12-21 after Phase 1 sign-off (`f764b95`)**. Phase 1 sourced numbers; Phase 2
judges *rules*: whether each categorical check and each modelling choice should exist, at what
threshold, and whether it may fail a plan. Companion to `docs/ai-workflow/phase1-sourcing-batch.md`.

## 1. Why these items

The rule-ablation audit (`reports/rule-ablation-audit.md`) shows 9 uncited categorical rules added in
one review pass (v3.2) carrying most categorical blocks on unconventional plans, and the
enabling-options ledger shows one mechanism added in v3.3 (lever inching) whose only user passes.
Phase 1 left two interpretation questions (rope terminations; shift hours) and one single-source
limit (Hatnub grade). Modelling choices with no literature value were deferred here (Phase 1 §3).

## 2. Roles, rounds and information barriers

| Round | Who | Receives | Returns |
|---|---|---|---|
| 1. Briefs | **Prosecution** and **Defence**: two fresh, zero-history Gemini subagents per item, written independently | §3 instructions for their side + one item block from §5 | JSON brief (§3) |
| 2. Rebuttal | Same two agents (or fresh ones given their own round-1 brief) | the other side's brief, once | ≤ 3 additional points or sources |
| 3. Verification | Claude (Verifier) | all cited sources | each source labelled `VERIFIED` / `CORRECTED` / `REJECTED` / `UNVERIFIABLE` (Phase 1 §5 method), appended to `evidence/source-verification-log.md` |
| 4. Judgement | **Judge A** and **Judge B**: two fresh, tool-disabled Gemini subagents | item block + both briefs + rebuttals + the verification label of every source | JSON verdict (§4) |
| 5. Implementation | Claude, one item per commit; Gemini cross-reviews (methodology rule 7) | verdicts | code/data change, audits re-run, effects recorded afterwards |

Nobody in rounds 1, 2 and 4 sees: plan names, plan verdicts or pass rates, which construction theory
a rule affects, rule-ablation or sensitivity reports, `docs/human-engineer-review-sheet.md`,
`docs/contested-constants.md`, concordance labels, or this section's §1. Item blocks are written
from the code's physics only. Dispatchers add nothing to the prompts.

## 3. Brief instructions (paste verbatim, choosing one side)

> You are one of two advocates in a structured review of a single rule in a physics-based
> feasibility checker for pre-industrial heavy construction (no engines; Bronze-Age materials,
> human and animal power). The rule is stated below with its current threshold.
>
> **Your side: PROSECUTION** — argue that the rule is too strict, unnecessary, or mis-specified, and
> propose the best alternative (relax, convert to a warning that cannot fail a design, replace with
> a derivation, or remove).
> **Your side: DEFENCE** — argue that the rule is physically necessary as written or should be
> tightened, and propose the best-supported threshold.
>
> Rules: (1) Every factual or numerical claim needs a published, checkable source: citation, DOI or
> stable URL, page/table, and a verbatim quote (≤ 60 words). Engineering handbooks, standards,
> experimental archaeology, excavation reports and physics textbooks are allowed. (2) Do not use any
> source that models how a specific pyramid was built. (3) A physics derivation is allowed if every
> input is sourced or stated as an assumption. (4) Do not guess numbers; say "no source found".
> (5) Argue your side honestly: list the strongest point against your own side too.
>
> Return JSON only:
> ```json
> {"item_id": "...", "side": "PROSECUTION|DEFENCE",
>  "proposed_outcome": "KEEP_HARD|TIGHTEN|RELAX|SOFT_WARNING|REPLACE_WITH_DERIVATION|REMOVE",
>  "proposed_threshold_or_formula": "...",
>  "arguments": ["..."],
>  "strongest_counterpoint": "...",
>  "sources": [{"citation": "...", "doi_or_url": "...", "locator": "...", "quote": "...",
>               "supports": "which argument, and the number taken from it"}]}
> ```

## 4. Judge instructions and decision rule (fixed before any brief is seen)

> You are a judge. Read the rule, both briefs and rebuttals, and the verification label of each
> source. Only `VERIFIED` or `CORRECTED` sources count as evidence; arguments resting only on
> `UNVERIFIABLE`/`REJECTED` sources count as assertions. Choose one outcome:
> `KEEP_HARD` | `TIGHTEN` (give value) | `RELAX` (give value) | `SOFT_WARNING` | `REPLACE_WITH_DERIVATION`
> (give formula, every input sourced or listed as an assumption) | `REMOVE`.
> A rule may fail a design (`KEEP_HARD`, `TIGHTEN`, `RELAX`, `REPLACE_WITH_DERIVATION`) only if its
> threshold or formula is supported by at least one counted source or by a derivation from counted
> sources and standard physics. Return JSON: `{"item_id", "outcome", "value_or_formula", "evidence_used":
> [...], "reasoning"}`.

**Decision rule (mechanical):**
1. Both judges choose the same outcome (values within 10% for numeric outcomes; the mean is used) →
   apply it.
2. Judges disagree on a *categorical rule* (T01–T09) → `SOFT_WARNING`: the check still runs and is
   reported, but cannot produce `PHYSICALLY_BLOCKED`.
3. Judges disagree on a *constant or definition* (T10–T13) → keep the current value/definition and
   its placeholder band; record the disagreement.
4. Decisions are written into §6 before any effect on plans is computed. Effects go to
   `docs/findings.md` afterwards and are never a reason to revisit a decision.

`SOFT_WARNING` needs a small engine change (an `advisories` list on `GateResult` that does not
affect `detailed_verdict`); it lands in its own behaviour-neutral, cross-reviewed commit before the
first soft-warning outcome is applied.

## 5. Item blocks (one per pair of advocates)

**T01 — Step-lever tread width.** When stone blocks are raised course by course with levers on the
stepped outer face of a pyramid-shaped structure (no ramp, no scaffolding), the check requires the
horizontal tread of each step, `tread = course_height / tan(face_slope)`, to be at least
`max(1.05 m, 0.90 × block edge length)`, to give footing for the block and a lever crew. Applies
below a set fraction of total height (see T02).

**T02 — Summit lever staging.** Above `summit_cap_height_frac = 0.80` of total height, the tread
check of T01 is replaced by a fixed minimum tread of `0.35 m` for lever staging near the apex. Judge
both the height fraction and the 0.35 m floor.

**T03 — Internal inclined-gallery counterweight handover.** For a structure with an internal inclined
gallery (here: begins at height 21.3 m, rises at 26.2° and ends at 42.9 m), a counterweight lift
that uses the gallery to raise a load above 45 m must receive the load at a handover level of at
least 41.5 m; lower handovers fail. These elevations are hardcoded for one site. Judge both the
geometric rule and whether site geometry should be in the checker.

**T04 — Single-rope-failure redundancy.** On ramps steeper than 15% without metal-age equipment,
if one of N parallel plant-fibre ropes breaks, the remaining N−1 ropes must hold the steady hauling
load statically (factor of safety ≥ 1.0, after rope derating). Otherwise the design fails.

**T05 — Wooden roller crushing.** Blocks moved on loose wooden rollers are checked with elastic
Hertzian line contact: roller radius 0.08 m, timber modulus 1.5 GPa, Poisson 0.35, one roller per
0.45 m of block length, and a 2.0 factor for uneven load sharing. Peak contact stress must stay
below the timber's perpendicular-to-grain bearing strength with factor of safety ≥ 1.15.

**T06 — Loose rollers on slopes.** Loose (non-captive) wooden rollers under a load are banned on
grades above 10% without metal-age equipment, for ordinary blocks and for very heavy single stones.

**T07 — Hauling on steep faces without redirection.** On tracks laid directly on a structure's face
or rolling cradles on grades above 25%, a human hauling team may not walk on the face itself; a
rope redirection at the top (beam, bollard or sheave) is required.

**T08 — Top-deck crowding for redirected hauling.** When steep-face hauling is redirected at the top,
all hauling teams working at once must fit on the top working platform: at most 0.35 people per m²
of platform area, and the rope train no longer than 0.85 × the platform side. The platform is taken
at the course at 88% of the course count.

**T09 — Lever inching of very heavy stones (an enabling mechanism, not a ban).** Stones of
200–400 t may be moved by short-stroke levering with timber pry-beams if: lever mechanical advantage
≤ 8 without metal-age equipment; ground slope ≤ 4%; corridor ≥ stone width + 8 m; ≤ 10 people per
1 m of perimeter lever slot; advance ≈ 35 m per day × (1 + 10 × grade). Judge whether each condition
and the pace are supported, too lenient or too strict.

**T10 — Rope terminations.** One rope-strength factor (`rope_splice_efficiency`, sourced band 0.45–0.95:
splices 0.80–0.95, knots and hitches 0.45–0.50) is applied to every rope. Should it be split into
splice-terminated and knot-terminated ropes, and which applies to ropes attached to sledges or
passing over beams/sheaves?

**T11 — Shift-hour definition.** Plans state `effective_shift_hours` (typically 8.5–9.5 h). Field
studies give the productive share of a *scheduled* hot-climate construction day as 0.40–0.64. The
checker multiplies the stated hours by a separate productive fraction (currently 0.85 for one
shift). Decide what `effective_shift_hours` should mean (scheduled vs net productive time) and which
productive fraction applies under that definition.

**T12 — Single-site grade cap.** A hard cap on ramp grade for one ramp type is set from one
measured ancient quarry ramp (≈ 29%, with flanking staircases and post holes, used to haul
travertine out of a quarry). Is one measured ramp an appropriate hard limit for ramps of that type
elsewhere, and should it be a hard cap, a soft warning, or a distribution?

**T13 — Modelling-choice constants.** For each, decide `KEEP` (as an explicit unsourced band),
`REPLACE_WITH_DERIVATION` (give it) or `REMOVE` (with what replaces it):
(a) check rules at one course (88% of courses) instead of every course; (b) usable fraction 0.85 of
a corridor's width for sheave banks; (c) minimum sheave spacing 0.18 m per rope; (d) 0.55 of the
workforce available to lever crews; (e) 0.65 of temporary-works and finishing time on the critical
path; (f) +0.55 effective quarry-face length per additional quarry bench; (g) a reference friction
0.18 used to scale haul pace; (h) 25 m safety gap between consecutive hauling teams on a ramp;
(i) 120 s extra dwell per load in internal tunnels.

### Errata to §5 (Claude, after rounds 1–2, before verification and judging)

Item blocks were checked against the code after both advocates on T09 reported a sign error.
Judges must receive these errata with the item block; the advocates did not have them.

- **T09 pace (description error, not a code error).** §5 said "advance ≈ 35 m per day × (1 + 10 ×
  grade)". The code is `days_per_block = max(2, distance / 35 m) × (1 + 10 × grade)`, i.e. the
  advance rate is `35 m/day ÷ (1 + 10 × grade)`: uphill moves are *slower*. Arguments in the T09
  briefs that rest on a sign inversion address the description, not the checker. Arguments that
  35 m/day itself is too fast for 200–400 t stones are unaffected.
- **T05 omission.** The roller contact length per roller is `max(0.50 m, 0.70 × block plan size)`;
  §5 did not state it. All other T05 inputs were stated correctly.
- All other item blocks (T01–T04, T06–T08, T10–T13) match the code at `3303198`.

## 6. Decisions

(Filled per item after judgement, before any effect is computed.)
