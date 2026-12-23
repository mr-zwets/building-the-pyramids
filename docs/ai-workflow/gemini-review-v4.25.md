# Review of `v4.25`

*Reviewer: Google Gemini*

## Bottom line

**Do not freeze `v4.25` yet.** I found **two material geometry bugs** — one in `v4.25`'s new deck-area rule (Point 1) that distorts the sealed-test `06b` prediction by `1.74 yr` and `2×` on the upper band, and one in `g2_geometry.py` exposed by breaking the Minimalist (Point 4) that **invalidates all four archived edge-ramp plans** (`Minimalist`, `Engineer`, `Sequencer`, `Leaning Ramp`) on 3D corner-pad geometry.

---

## 1. Room to set blocks near the top (Fix 7, [`g6_throughput.py:373-383`](../../src/pyramids/engine1/g6_throughput.py#L373-L383))

- **Should setting crews stand in the open road?** **No.** One side back from arrival, the road floor sits `2–7 m` below the active course deck and is an active haulage lane. Excluding the open notch from `free_m2` is physically right.
- **What is wrong in `v4.25` (material for the sealed test; 0% effect on archived plans):**
  - `channel_notch_m3(1.0 / grade, road_w, tan_pyr, n_ch)` assumes each channel cuts an independent triangle of length $s_{\max} = w \tan\alpha / g$ without overlapping corners or adjacent channels.
  - On [`06b-rosell-roig-steelman.yaml`](../../plans/baselines/06b-rosell-roig-steelman.yaml) (`4` channels, `w = 7.2 m`, `g = 0.12`), $s_{\max} = 76.4\text{ m}$, so `v4.25` subtracts **`1,100 m²` on every course**. From Course 179 (`L = 32.8 m`, `area = 1,073 m²`) to Course 210, `free_m2` goes **negative** (`-26.7 m²` at C179), clamping `max_deck_crews` to **`1` crew (`17.3 blk/day`) for 32 straight courses** (`724.8 days` = `2.42 yr` for just `12,568` blocks!).
  - Computing the **exact 2D solid deck polygon** (union of the 4 tapering notches inside the `L × L` square):

| Plan / course | `L` (m) | Deck `area` (m²) | `v4.25 free_m2` (`crews`) | Exact 2D `free_m2` (`crews`) |
| --- | ---: | ---: | ---: | ---: |
| `06b` C165 (`4ch, 7.2 m, 12%`) | `45.6` | `2,080` | `980.2` (`21`) | `1,249.2` (`27`) |
| `06b` C179 (`4ch, 7.2 m, 12%`) | `32.8` | `1,073` | **`-26.7` (`1`)** | **`455.7` (`10`)** |
| Valid tapered RR-like C160 (`4ch, 3.2 m`) | `49.9` | `2,494` | `2,276.9` (`50`) | `2,277.0` (`50`) |
| Valid tapered RR-like C195 (`1ch, 3.2 m`) | `18.2` | `330` | `275.9` (`6`) | `278.1` (`6`) |
| Minimalist `open_channel_top` C200 (`1ch, 6.82 m`) | `13.8` | `191` | `4.1` (`1`) | `46.3` (`1`) |

- **Quantified effect:**
  - On **`06b`**: replacing `v4.25`'s double-counted subtraction with exact 2D free area cuts `C141–210` from `1,060.8 d` (`3.54 yr`, **`91.7 blk/day`**) to `540.0 d` (`1.80 yr`, **`180.0 blk/day`**) — **`-1.74 yr` on stacking alone**!
  - **Why this matters for the sealed test:** Even if Rosell Roig's Figshare plans keep channels running high enough to fail our `G2` pitch check (like `06b`), `G6` still runs on them. Without capping the notch overlap, any such Figshare config will hit `free_m2 <= 0`, clamp to 1 setting crew, add `~1.7 yr` of fake time, and artificially tank `U1`, `U1b`, and `U2`.
  - **On archived plans:** **No change** (on non-overlapping channels the formula only double-counts small corner overlaps; at Minimalist C200 both `4.1` and `46.3 m²` give `1` crew).
  - **Fix:** Cap each channel's cut to its perimeter spacing `perim / n_ch` (trapezoid when $s_{\max} > \text{perim}/n_{\text{ch}}$) and subtract the corner overlaps (or cap notch area at `L^2 - max(0, L - 2*w)^2` when channels wrap all sides).

---

## 2. Opposite roads of a single channel (Fix 2, [`g2_geometry.py:519-531`](../../src/pyramids/engine1/g2_geometry.py#L519-L531))

- The half-turn reduction `opposite_m = max(0.0, req_width - half_turn_m / tan_pyr_site)` is **algebraically right** for an open channel (and `0.0` for a tunnel when `half_turn_m >= 5.0 m`).
- **Two caveats:**
  1. `half_turn_m = 2.0 * L * grade` ignores flat corner pads, so it inherits the flat-pad overestimate in Finding 4.1 below (at Minimalist C200, flat `6.8 m` pads reduce the actual half-turn rise from `4.36 m` to `0.10 m`, leaving `6.74 m` of opposite notch instead of `3.43 m`).
  2. It checks `req_width` rather than `channel_w = max(req_width, corner_turn_pad_m)`, though the separate `pad > 0.5 * L` hard fail already catches opposite pads exceeding `L` (tested at C182: hard-failed as expected).
- **Archived-plan impact:** None on its own (coupled to Finding 4.1 below).

---

## 3. Weighting of narrow lanes (Fix 13, [`stochastic.py:54-60`](../../src/pyramids/micro_des/stochastic.py#L54-L60))

- Weighting `brittleness = 1.0 + 0.35 * (on_one_lane / sum(work))` by `lift_days` is **physically sound** and fixes the old all-or-nothing cliff (`Minimalist` 1-lane share = `6.1% → 1.021`; `Engineer` = `24.2% → 1.085`).
- **One related gap exposed in [`stochastic.py:110`](../../src/pyramids/micro_des/stochastic.py#L110):** `base_transition_years` — which **includes `channel_refill_years`** (`2.51 yr` on Minimalist, `4.09 yr` on Sequencer, `3.43 yr` on `06b`) — is added **unshocked (`× 1.0`)**, even though every open channel finishes its final strip on a single bidirectional lane. On `Sequencer`, `4.09 yr` (~25% of total time) of single-lane haulage receives zero friction, breakdown, khamsin, or brittleness shock.
- **Archived-plan impact:** Fix 13 itself is clean; shocking `channel_refill_years` would raise `P90` on edge-ramp plans by roughly `+0.5–1.0 yr` (Minimalist `24.4 → ~25.0 yr`, still well under `27 yr`; Sequencer could be nudged near `27 yr`).

---

## 4. Breaking the Minimalist ([`2026-12-23-minimalist-one-rubble-ramp/plan.yaml`](../../plans/agent-runs/2026-12-23-minimalist-one-rubble-ramp/plan.yaml))

Three concrete breaks — **#4.1 is a hard geometric bug in the engine that changes archived verdicts**; **#4.2 and #4.3 expose where the Minimalist's `19.0 yr` score leans on lenient modeling**:

### 4.1 (MATERIAL — changes archived verdicts) `g2_geometry.py:493` ignores flat corner pads in the vertical pitch of open channels
[`g2_geometry.py:493`](../../src/pyramids/engine1/g2_geometry.py#L493) computes:
```python
vert_pitch = (4.0 * check_c.side_length_m * phase.grade_tan_theta) / _ramp_channels(phase)
```
Unlike `ZIGZAG_RAMP` (which already subtracts `2.0 * corner_turn_pad_m` at [`g2_geometry.py:361,378`](../../src/pyramids/engine1/g2_geometry.py#L361-L378)), `INTEGRATED_EDGE_RAMP` assumes the road climbs at `grade_tan_theta` along the **full outer perimeter `4 * L`**, straight through both flat corner turning pads.

- On a **Minimalist** side of length `L`, two flat corner pads take `2 * pad`, leaving only `L - 2 * pad` of sloping ramp:
  - **`open_channel` at C174 (`L = 37.51 m`, `pad = 16.6 m`, `g = 14.5%`):** `37.51 - 2 × 16.6 = 4.31 m` of ramp per side (less than a quarter of one `19.5 m` sledge train!).
  - **`open_channel_top` at C200 (`L = 13.84 m`, `pad = 6.80 m`, `g = 15.8%`):** `13.84 - 2 × 6.80 = 0.24 m` (24 cm!) of ramp per side — the two flat corner pads touch each other!
- Even solving the **exact 3D side-by-side recurrence on the tapering pyramid** (accounting for the pyramid widening by $2\,dz/\tan\alpha$ going down each side, where each side rises $dz = g\,(L_{\text{hi}} - 2\,\text{pad}) / (1 - g/\tan\alpha)$):

| Archived plan & phase | `L` / `w` / `pad` (m) | Required back-wall pitch | Engine `4Lg/n` | Exact 3D centerline (`L - w`, zero flat pads) | Exact 3D **flat pads** (`L - 2·pad`) | Max course flat pads clear |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Minimalist** `open_channel` (`C81–174`) | `37.5 / 12.8 / 16.6` | `21.13 m` | `21.76 m` | `23.57 m` | **`4.11 m`** | **C153** (21 short) |
| **Minimalist** `open_channel_top` (`C175–200`) | `13.8 / 6.8 / 6.8` | `8.68 m` | `8.74 m` | **`7.65 m`** | **`0.26 m`** | **C191** (9 short) |
| **Engineer** `edge_channel` (`C138–200`) | `13.8 / 6.4 / 5.7` | `8.15 m` | `8.58 m` | **`7.87 m`** | **`2.58 m`** | **C193** (7 short) |
| **Sequencer** `one_road` (`C101–160`) | `49.9 / 14.0 / 14.0` | `17.82 m` | `23.97 m` | `25.86 m` | **`15.79 m`** | **C156** (4 short) |
| **Sequencer** `narrow_road` (`C161–175`) | `36.5 / 10.5 / 10.5` | `13.36 m` | `17.52 m` | `18.70 m` | **`11.15 m`** | **C171** (4 short) |
| **Leaning Ramp** `edge_channel` (`C113–188`) | `24.2 / 6.6 / 8.7` | `11.07 m` | `11.64 m` | `12.70 m` | **`4.92 m`** | **C178** (10 short) |

- Notice two things:
  1. **Even with zero flat corner pads** (impossibly sloping straight through 90° turns along the inset centerline `L - w`), both **Minimalist C200 (`7.65 < 8.68 m`)** and **Engineer C200 (`7.87 < 8.15 m`)** still overlap themselves!
  2. **With level turning pads** (matching `ZIGZAG_RAMP`'s rule), **all four archived edge-ramp plans fail `G2`** (`PHYSICALLY_BLOCKED`). To clear in 3D, Minimalist's `16.6 m` pad phase must stop by **C153** (not C174), and its top channel must stop by **C191** (not C200) — pushing 21 courses onto the slower 1-lane road and 9 more courses onto tip levers.

### 4.2 The `16.6 m` pad gets **`pad_places = 3`**, skipping `empty_turn_share` completely
- In [`ramp_kinematics.py:123-131`](../../src/pyramids/engine2/ramp_kinematics.py#L123-L131), `pad_places` divides `16.6 m` by the bare-sledge turn box `4.170 m` (zero haulers!) and returns **`places = 3`**.
- Because `places = 3 > lanes_up = 2`, line 240 **skips `empty_turn_share` completely** (`lanes_per_place = 1.0`, zero return-sledge turn delay). The engine assumes **two `19.5 m`-long loaded haul trains (`72` people each) PLUS one descending empty sledge and its `72` returning haulers (`216` people + `3` sledges)** all make simultaneous `90°` turns on a single `16.6 × 16.6 m` square (`276 m²`, `1.28 m²/person`) with zero interference!
- Meanwhile `G5` itself flags that even **one** `20 m` train does not fit on the `16.6 m` pad. As Minimalist's own `trace.md` shows, forcing one sledge to turn at a time raises base time from `19.0` to `24.5 yr` and **`P90` from `24.4` to `33.1 yr` (`33%` on-time)**. At a minimum, `pad_places` should not award `3` interference-free turn slots when a single crew train already exceeds `corner_turn_pad_m` (turning off `empty_turn_share` here is clearly too lenient).

### 4.3 Minor weaknesses in Minimalist's `south_ramp` and `open_channel_top`
- **`18%` wet-clay straight ramp (`34.1 m` wide, `65 m` high) gets zero slope condition:** Fix 6 extended `hatnub_max_grade` to `STRAIGHT_RAMP`, but `hatnub_max_grade = 0.29` was sized for a *stepped* Hatnub ramp with bollards. So an **unstepped `18%` (`10.2°`) wet-clay rubble ramp** hauling **`60 t` granite beams** (`250 kN` breakaway, `833` haulers in `22` files = `42 m` train + `7.5 m` beam) gets no slope warning at all. Its base width is `200.6 m` (just `6.7 m` under `0.9 × 230.3 m`; at `c = 0` it expands to `242 m > 230.3 m`, wider than Khufu).
- **Quarry benches:** Minimalist uses `quarry_active_benches = 5`. At `3` benches (comparable to earlier Khufu plans), it slows to `22.10 yr` (`P90 = 26.97 yr`, right on the `27 yr` edge).
- **`open_channel_top` (`lane_width_m = 6.82 m`, `corner_turn_pad_m = 6.8 m`):** The pad is `2 cm` narrower than the lane (not flagged by `G2`), and `6.82 m` puts **8 abreast files of haulers** across `6.8 m` to pull a single `1.2 m`-wide block (`1.9 t`), purely to get `8 × 6 = 48` max crew against `47` required.

---

## 5. The Red Pyramid result ([`red-pyramid-test-rules.md`](../../docs/ai-workflow/red-pyramid-test-rules.md))

The report is candid and avoids overclaiming (explicitly noting non-blindness, unmeasured course heights/block weights, and the Giza-copied `900 m` quarry front). Two things to tighten:

1. **Report the 4-year share both with and without the `1.30 yr` ramp head start:** [`scripts/red_pyramid_forward.py`](../../scripts/red_pyramid_forward.py) measures 4.0 years from `Course 1` (`t = 0`), giving **`71.5%`** (Course 51, `z = 36.9 m`). Measured from **project start** including `head_start_years = 1.30 yr`, the 4-year share is **`51.4%`** (Course 33, `z = 23.9 m` — still passing the `50%` rule, and actually closer to *"some 30 courses higher"*). Showing both prevents misreading `72%` as evidence that the engine runs too fast.
2. **Soften line 62 (*"There is no sign any more that the engine is too slow"*):** With `3` benches (`17.2 yr`, `52%`) or a `450 m` quarry front (`21.1 yr`, `40%`), the stone ramp sits at or past the long reading (`17 yr`), and **no valid plan reaches the short reading (`10–11 yr`)** (the `10.6 yr` open-roads plan fails `G2` in `v4.25`). Fairer phrasing: *"With a Giza-sized quarry (`900 m`, `4–5` benches), the engine fits the long reading (`17 yr`) and the 4-year mark, removing the earlier concern that it was uniformly too slow — though it still cannot match the short reading (`10–11 yr`)."*

---

## 6. The updated sealed-test draft ([`blind-test-predictions-draft.md`](../../docs/ai-workflow/blind-test-predictions-draft.md))

- **The new `U2` scope-matching table (lines 47–55) is solid and fair.** Matching stacking vs. stacking+filling from file/column metadata before opening results — and requiring **both** to pass if ambiguous — cleanly eliminates the definition trap and slope-sign inversion. The additions to `U1`, `U2b`, `U2c`, Step 3 defaults, and the conclusions table are all fair.
- **One required update before freezing:** Once Point 1's `free_m2` double-counting bug is fixed, recompute lines 40–43 (`06b` will move from `92` to `~180 blk/day` on `C141–210` and from `16.3 yr` to `~14.5 yr` stacking). Otherwise the pre-freeze numbers in the draft reflect a known overlap artifact rather than the frozen engine's true prediction.
