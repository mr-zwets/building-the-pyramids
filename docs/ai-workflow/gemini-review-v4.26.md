# Review of `v4.26`

*Reviewer: Google Gemini*

## Bottom line

1. **`free_deck_m2()` (Point 2) and `pads_notch_m3()` (Point 3) are verified sound.** Every updated `06b` number in [`blind-test-predictions-draft.md`](../../docs/ai-workflow/blind-test-predictions-draft.md) reproduces cleanly (`409 / 450 / 169 blk/day`, `14.6 / 17.6 / 19.5 yr`).
2. **One engine bug in `road_gaps()` (Point 1):** scaling `sides` when channel count changes (`winding_road.py:66`) is too lenient in **both** directions (`2→1` and `1→4`). **Changes no archived plan**, but should be fixed before freezing.
3. **One major physical loophole breaks the repaired steep-ramp plan (Point 4):** calling a `6`-lane, `25.8 m`-wide wet-clay ramp `hatnub_ramp` lets all `5` files of haulers (`4.25 m` wide) occupy `99%` of a `4.3 m` lane with **zero** wet-clay footing penalty and **zero** width charged for flanking staircases. Either it has no flanking stairs (→ `22.9 yr`, `P90 = 30.8 yr`, 3 new G5 conditions) or it pays staircase width (→ `21.0 yr`, `668k m³` masonry, `-21%` quarry margin). **Changes the leading archived plan (`steep-ramp-repaired`) by `+1.9` to `+3.8 yr` (`+10%` to `+20%`) and pushes `P90` past `27 yr`.**

---

## 1. Walk along the open roads ([`winding_road.py:38-72`](../../src/pyramids/engine1/winding_road.py#L38-L72), `road_gaps`)

- **Core side-by-side climb formula (line 59):** Verified exact for `share = 1.0`: climbing from `side_m` between two `level_pad_m` squares gives $dz = g\,(L - 2p) / (1 + g/\tan\alpha)$. (For fractional `share < 1`, the denominator should technically be `1 + share * g / face_tan`, a `< 2%` difference only for 3-channel ramps.)
- **Is scaling `sides` when the number of roads changes (line 66) right? No — it is too lenient in both directions:**
  - **`n_old > n_new` (e.g., `2 → 1` channels):** Suppose at course `first` (`1` side below the phase change), Road A is on South and Road B is on North (`sides = 2`). Road A climbs 1 side to East, enters `1`-channel (`sides = 1` left), and Road B stops at West. After **1 more side (`2` sides total)**, Road A arrives on the North face directly above Road B's open channel! Yet line 66 scales `sides = 1 * (2 / 1) = 2`, walking **3 sides total** (`+50%` fake clearance).
    - *Reproduced:* On a synthetic `2-ch (C1–140) → 1-ch (C141–165)` plan (`pad = 8 m`, `need = 10.18 m`), `road_gaps` jumps **upward** from `~13.2 m` (inside `2-ch`) to `16.33 m` at C133 and `14.65 m` at C140 even as the pyramid narrows.
  - **`n_old < n_new` (e.g., `1 → 4` channels):** When `one_ch` ends at C130 and `four_ch` opens on all 4 faces at C131, a new channel starts directly above C130's face (`0` sides above the switch). Yet `road_gaps` walks 1 full side in `one_ch` before checking `phase_at[course]` and then adds `3 * (1/4) = 0.75` sides more, reporting `rise = 10.99 m` (`PASS`) at C130.
  - **Fix:** Never scale `sides` up when `n_new < n_old` (the old roads' notches still exist on the other faces, so `sides` simply keeps counting down). When `n_new > n_old`, cap remaining `sides` at `min(sides, 4.0 / n_new)` (or `0` on the face where a new channel opens).
  - **Archived-plan impact:** **None.** Only `Sequencer` changes channel count (`two_roads` C1–100 `n=2` → `one_road` C101–160 `n=1`), where `L = 108 m` at C100 already clears easily (`tightest` is at C84 inside `two_roads`: `19.40 > 17.82 m`).

---

## 2. Room on the deck ([`winding_road.py:98-137`](../../src/pyramids/engine1/winding_road.py#L98-L137), `free_deck_m2`)

- **Verified sound — matches an independent exact 2D tapering-pyramid calculation to `< 0.5%` on 4-road plans:**

| Course | `L` (m) | `v4.26 free_deck_m2` (`crews`) | Independent tapering-pyramid 2D (`crews`) |
| --- | ---: | ---: | ---: |
| `06b` C141 (`4ch`) | `68.3` | `3,458.3 m²` (`76`) | `3,445.7 m²` (`76`) |
| `06b` C165 (`4ch`) | `45.6` | `1,154.4 m²` (`25`) | `1,157.2 m²` (`25`) |
| `06b` C179 (`4ch`) | `32.8` | `399.7 m²` (`8`) | `401.5 m²` (`8`) |
| `06b` C190 (`4ch`) | `22.5` | `77.9 m²` (`1`) | `78.4 m²` (`1`) |
| `06b` C200 (`4ch`) | `13.8` | `0.0 m²` (`1`) | `0.0 m²` (`1`) |
| Steep-Ramp-repaired C182 (`1ch`) | `29.7` | `608.8 m²` (`13`) | `656.0 m²` (`14`) |
| Steep-Ramp-repaired C200 (`1ch`) | `13.8` | `64.4 m²` (`1`) | `82.3 m²` (`1`) |

- On `4` roads, `back = 0` dominates every side so the constant-`side_m` approximation has negligible error (`< 0.5%`). On `1` road, it is slightly conservative by `3–7%` (`< 0.05 yr`). **No issues.**

---

## 3. Stone left out above a level pad ([`winding_road.py:93-95`](../../src/pyramids/engine1/winding_road.py#L93-L95), `pads_notch_m3`)

- **The formula $\frac{1}{3} p^3 \tan\alpha$ is exact:** integrating $z = \min(x, y)\tan\alpha$ over $[0, p]^2$ yields $2\tan\alpha \int_0^p \frac{x^2}{2}\,dx = \frac{1}{3} p^3 \tan\alpha$, and it joins cleanly onto the sloping run `path_m = dz / grade` with zero overlap and zero gap.
- **Two minor notes (neither changes any archived plan by >1%):**
  1. `SHORTEST_CLIMB_M = 12.0` (`winding_road.py:88`, `g6_throughput.py:308`) clamps `L - 2*pad` on the top 8 valid courses (`C193–200`, where `L - 2*pad` drops to `5.44 m`) of both `Steep-Ramp-repaired` (`turns = 4.7` vs `5.8` true) and `Minimalist-repaired` (`9.6` vs `10.9` true). Impact `< 0.05 yr`.
  2. `g6_throughput.py:572-575` puts `100%` of `pads_notch_m3` (`8,581 m³`, `23.8%` of `open_channel` refill on Minimalist-repaired) into the first, fastest refill strip rather than splitting it across strips down to the final `0.42×` strip. Impact `~0.15 yr` (`< 1%`) on Minimalist-repaired and `< 0.02 yr` on Steep-Ramp-repaired.

---

## 4. Breaking the repaired steep-ramp plan ([`2026-12-23-engineer-one-steep-ramp-repaired/plan.yaml`](../../plans/agent-runs/2026-12-23-engineer-one-steep-ramp-repaired/plan.yaml))

### 4.1 (MATERIAL — breaks the leading plan) The `hatnub_ramp` free-staircase loophole
`steep_south_ramp` runs `C1–137` (`z = 101.2 m`) at `grade = 22.75%`, `lanes_up = 5, lanes_down = 1`, `lane_width_m = 4.3 m`, `lubricant = wetted_tafla_sleepers`, and `edge_type = hatnub_ramp`.
- Because it is labeled `hatnub_ramp`, `ramp_kinematics.py:136-148` and `g5_traction.py:676` exempt it from `footing_factor(0.2275) = 0.624` and from the new `v4.26` wet-clay-without-steps condition — assuming haulers walk on Hatnub-style flanking stone staircases beside the sledway.
- **Yet `g5_traction.py` and `ramp_kinematics.py` pack `int(4.3 / 0.85) = 5` files of haulers (`4.25 m` wide!) inside each `4.3 m` lane** — leaving **`0.05 m` (5 cm)** for a sledway and staircases! You cannot fit both a `~1.8 m` smooth wetted-clay sledway and `4.25 m` of stone stairs in `4.3 m` (nor `22` parallel files of granite haulers across `25.8 m` of block lanes).
- Testing both physically consistent interpretations on `v4.26`:

| Variant of `steep-ramp-repaired` | Base years | `P90` | Ramp masonry | Central quarry margin | New G5 conditions |
| --- | ---: | ---: | ---: | ---: | --- |
| Archived (`hatnub_ramp`, `4.3 m/lane`) | `19.10 yr` | `26.2 yr` | `580k m³` | `-14.5%` | — (`9` total) |
| **No flanking stairs** (evaluated as `straight_ramp`, `footing_factor = 0.624`) | **`22.88 yr`** | **`30.8 yr`** | `580k m³` | `-14.5%` | **+3** (`23%` wet clay; `260 > 215` lane cap; `1,094 > 946` granite cap) |
| **With flanking stair width** (`4.25 m` stairs + `1.8 m` sledway + `0.6 m` bollards = `6.65 m/lane`, `40 m` road) | **`20.97 yr`** | **`~28.5 yr`** | **`668k m³`** | **`-21.0%`** | Same `9` |
| **Keep `4.3 m/lane` with real flanking stairs** (`floor((4.3 - 1.8)/0.85) = 2` files/lane instead of `5`) | Fails packing | — | — | — | Crew `163` needs `82` ranks (`93 m` train > `86`-person lane cap) |

- **Archived-plan impact:** **Material.** Closing this loophole (either subtracting sledway width from Hatnub stair files, or applying `footing_factor` whenever haulers share the wet sledway) adds **`+1.9` to `+3.8 yr` (`+10–20%`)** to `steep-ramp-repaired` and pushes its `P90` above `27 yr` (`28.5–30.8 yr`). It does not affect `06b` or the sealed test.

### 4.2 Other brittle points on `steep-ramp-repaired`
- **Quarry benches & stone:** Already `14.5%` over the central quarry volume (`3.07M m³`, `97 m` over the quarry blocking `137k m³`), and relies on `quarry_active_benches = 5`. At `3` benches it slows to `23.17 yr`, **`P90 = 29.02 yr` (`68%` on-time)**.
- **Pad width mismatch (`edge_channel`):** Declares `corner_turn_pad_m = 5.7 m` on a `6.4 m` road. `winding_road.py` upgrades it to `level_pad_m = 6.4 m` (leaving just **`+7 mm`** clearance at C182: `8.153` vs `8.146 m`), while `g5_traction.py` and `pad_places` still read the raw `5.7 m` (`report.json:100` prints *"longer than the 5.7 m pad"*). Minor (`< 1%`), but `level_pad_m` should be used consistently.

---

## 5. Reason for not changing 4.2 (three sledges on a `16.6 m` pad)

- **Do three sledges in three `4.26 m` lanes hinder each other on a `16.6 m` pad? Yes.**
  - Concentric `4.26 m` lanes avoid crossing only for **self-propelled vehicles**. A `2.5 t` sledge pulled by a **`16.5 m` straight rope team** must be hauled straight forward into its corner box before turning `90°` — so the innermost lane's `16.5 m` rope team extends to `x = 19.5 m`, **cutting straight across the exits of both outer lanes** (and `3 m` past the far wall of the `16.6 m` pad), while the middle lane's team extends to `x = 23.8 m` across the outer lane.
- **Practical call:** Since `Minimalist-repaired` is already `22.0 yr` (`P90 = 29.6 yr`, `69%` on-time) and no longer the top plan — and both the 2-sledge (`22.9 yr`) and 1-sledge (`28.4 yr`) sensitivities plus the G2/G5 conditions are explicitly reported — keeping the code unchanged is defensible, **provided** the text in [`v4.26-decisions.md:23`](../../docs/ai-workflow/v4.26-decisions.md#L23) drops the claim that *"the crews do not cross."*

---

## 6. Sealed-test draft ([`blind-test-predictions-draft.md`](../../docs/ai-workflow/blind-test-predictions-draft.md))

- **All updated numbers verified exact:** `409.1 / 449.7 / 169.3 blk/day` (ratio `0.41`), `14.55 yr` stacking, `17.58 yr` stacking+filling, `19.48 yr` total; `7%–13%` with filling `17.54–17.83 yr`, without filling `12.95–14.96 yr`.
- **The draft itself is fair and ready to freeze.** Notice also that neither Finding #1 (`road_gaps` channel-count transition) nor Finding #4.1 (`hatnub_ramp` flanking-stair width) affects `06b`'s `G6` numbers — so fixing both for `v4.27` will clean up the engine (and the Khufu leaderboard) without changing the sealed-test `06b` predictions.
