# The Sealed Test: Files and Steps

> **Done on 2026-12-23. The engine failed on building time and on speed by height. [Results](results.md).**

Written by Claude on 2026-12-23, before anything was opened. What we expect and what each result means is in [the prediction file](../blind-test-predictions-draft.md). The limits are in [`preregistered-validation.md`](../../preregistered-validation.md).

## The freeze

Engine `v4.27`, commit `9759bc9`. [`freeze.json`](freeze.json) holds the git fingerprints of the code (`src`), the data (`evidence`), plan `06b` and the package versions. [`scripts/sealed_test.py`](../../../scripts/sealed_test.py) refuses to run if any of them differs. Known errors in other parts wait until the test is done.

## Who sees what

| Step | Who | Sees his results? |
|---|---|---|
| Split the data into `inputs-raw.json` and `results.json`, and write their SHA-256 to `seals.json` | A separate agent | Yes. It tells the others only which inputs and tests exist |
| Turn his inputs into plans and `inputs.json` | Claude | No |
| Check that translation | A second model | No |
| `predict`, commit, push with the owner's permission | Claude | No |
| `compare` | Claude | Yes, from here on |

`results.json` stays outside the repository until the predictions are committed.

## Formats

**`inputs.json`** (ours, after translation)

```json
{"his_time_covers": "stacking | stacking_and_filling | whole_layers | unclear",
 "rock_core_m3": 0,
 "configurations": [{"name": "...", "plan": "plan-file.yaml",
   "sledge": {"mass_kg": 0, "grade": 0, "mu_k": 0, "pull_n": 0}}]}
```

**`results.json`** (his)

```json
{"configurations": [{"name": "...", "years": 0, "band_rates": [0, 0, 0], "haulers": 0}],
 "cumulative_volume_m3": [[0, 0]]}
```

`band_rates` are blocks a day in courses 1-50, 51-140 and 141-210. If his layers are numbered differently, the bands are matched by height. What is missing is left out.

## Choices the registered tests left open

Settled now, each time the stricter or plainer way:

- **Several plans:** U1, U1b, U2 and U3 pass only if **every** plan passes.
- **U3** compares the steady pull (weight along the slope plus sliding friction, divided by the pull per person, rounded up). No starting jerk and no reserve. If his inputs lack one of the four numbers, the test is `NOT_IN_DATASET`.
- **U4** compares the outer shape, casing included. If his inputs say that a rock core is left out, its volume is subtracted from ours too, and only heights above 12 m count.
- **A plan of his without a prediction** stops the comparison. Plans we cannot express are named before the prediction and left out of both files.
