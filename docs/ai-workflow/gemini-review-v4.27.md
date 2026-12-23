# Review of `v4.27`

*Reviewer: Google Gemini*

## Main question: Is there anything left that would change the edge-ramp numbers of the sealed test?

**No.** All five `v4.27` checks pass (`14/14` in `tests/test_v427_steps_and_changing_roads.py`), every updated `06b` figure in [`blind-test-predictions-draft.md`](../../docs/ai-workflow/blind-test-predictions-draft.md) reproduces cleanly, and a sanity sweep across tapered and uniform `4 / 2 / 1`-channel edge-ramp designs at `7%–13%` shows smooth, artifact-free rates and refill times. **`v4.27` is ready to freeze for the sealed test.**

---

## Check of items 1–5

### 1. Who walks on the steps ([`ramp_kinematics.py:151-157`](../../src/pyramids/engine2/ramp_kinematics.py#L151-L157), [`g5_traction.py:709-725`](../../src/pyramids/engine1/g5_traction.py#L709-L725))
- **Is the average grip `(on_steps + (files - on_steps) * grip) / files` fair?** **Yes, mathematically exact.** If all `files` in a lane have the same number of ranks `R`, total pull is $R\,f_{\text{full}}\,(\text{on\_steps} + (\text{files} - \text{on\_steps})\,\text{grip}) = n_{\text{crew}}\,f_{\text{full}}\,\bar{g}$.
- **Minor caveats (none touch edge ramps or the sealed test):**
  - `on_steps = int((width_m - strip_m) / file_m)` assumes adjacent lanes share stair strips between sledways (so `2.6 m` fits `3` files); on an isolated single lane with a centered sledway split into two `1.3 m` side stairs, only `2` files fit. Already cleanly disclosed as a G5 condition.
  - `g5_traction.py:711` takes `lane_m` from the first `HATNUB_RAMP` phase if a plan has multiple Hatnub phases of different widths. No effect on current archived plans or edge ramps.

### 2. Walk where the number of roads changes ([`winding_road.py:57-64`](../../src/pyramids/engine1/winding_road.py#L57-L64))
- **Verified sound** for decreasing channels (`n_new <= n_old`: `sides` is no longer scaled up) and for the fractional-side denominator `1 + share * grade / face_tan` (line 51).
- The modulo `math.fmod(sides + 1e-9, between)` with `0.0 if sides < 1e-6` is clean for evenly spaced added roads. The only tiny edge case is an immediate `1 → 4` increase at `first = phase.course_end` on a very wide lower course (the loop walks 1 side before seeing the new phase, so it wouldn't catch a `0`-side same-face collision at `z_switch`). That never occurs when channels taper upward, affects no archived plan, and never touches `G6` or the sealed-test numbers.

### 3. The Sequencer at Course 100
- **You were right and my `v4.26` review missed this.** Hand calculation at Course 100 (`L = 108.04 m`, `pad = 14.0 m`, `g = 0.12`, `tan_pyr = 1.273`):
  - Side 1: $dz_1 = 0.12 \times (108.04 - 28.0) / (1 + 0.12 / 1.273) = 8.777\text{ m}$
  - Side 2 ($L_2 = 108.04 - 2 \times 8.777 / 1.273 = 94.25\text{ m}$): $dz_2 = 0.12 \times (94.25 - 28.0) / 1.0943 = 7.266\text{ m}$
  - Total 2-side rise: **`16.043 m`** (engine: **`16.033 m`**) **`< 17.819 m` needed** (already overlapping from Course 95: `17.15 < 17.82 m`).
- In `v4.26` I had eyeballed `2 × 80 × 0.12 ≈ 19.2 m` without subtracting the pyramid taper across the two sides. Fixing the scaling bug in `v4.27` caught a real overlap on `Sequencer`.

### 4. Filling the pads strip by strip ([`g6_throughput.py:575-580`](../../src/pyramids/engine1/g6_throughput.py#L575-L580))
- **Verified exact.** Since corner volume scales as $V(p) = \frac{1}{3}p^3\tan\alpha \propto p^3$, each strip $k = N, \dots, 1$ fills $\frac{k^3 - (k-1)^3}{N^3}$ of the corner volume and sums to `1` exactly whenever `pad <= road_w` (true on `06b` and standard edge-ramp plans; slightly conservative by `< 0.05 yr` when `pad > road_w` as on Minimalist).

### 5. Numbers in [`blind-test-predictions-draft.md`](../../docs/ai-workflow/blind-test-predictions-draft.md)
- **All reproduced to `0.01`:**
  - `06b` (`infinite_base`): `C1–50 = 409.1`, `C51–140 = 449.7`, `C141–210 = 169.3 blk/day` (ratio `0.41`).
  - Durations: `14.45 yr` stacking (`14.5`), `17.77 yr` with filling (`17.8`), `19.67 yr` total (`19.7`).
  - `7%–13%` slope sweep: with filling `17.75–18.07 yr` (`17.7` to `18.1`); without filling `12.79–14.86 yr` (`12.8` to `14.9`).
