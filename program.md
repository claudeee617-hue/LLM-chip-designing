# chipforge autoresearch — program.md

This file is the human-written contract for the autonomous research loop.
It follows the layout of karpathy/autoresearch: the human edits this file,
the loop edits the design, and one fixed metric decides keep or discard.

## Goal

Maximize the efficiency score of the `mat8` INT8 matrix-multiply tile:

    score = effective_GOPS_per_Watt * accuracy

Higher is better. The design must stay feasible.

## Fixed evaluation (do not change to game the score)

- `chipforge/evaluate.py` — the metric and the feasibility gates.
- `chipforge/design/verify.py` — golden-model checks and RTL structure check.
- `chipforge/design/ppa.py` — the PPA proxy constants.
- `chipforge/design/model.py` — bit-accurate wrap semantics.

## What the loop may change

Only the design knobs in the `ChipSpec`:

| knob | allowed values |
|------|----------------|
| `array_n` | 2, 4, 8, 16, 32 |
| `acc_width` | 16, 24, 32 |
| `pipeline_stages` | 1, 2, 3, 4 |
| `sram_kb` | 64, 128, 256, 512, 1024, 2048 |
| `freq_mhz` | 200..1600, step 50 |

## Feasibility gates

- Verification passes (6/6 checks).
- Accuracy >= `min_accuracy` (default 0.99).
- Area <= `max_area_mm2` (default 12.0).
- Power <= `max_power_mw` (default 150.0).
- Clock <= the timing limit from `max_feasible_freq`.

## Loop

1. Baseline: evaluate the start spec. Log it as iteration 0.
2. Propose one candidate design.
3. Evaluate it with the fixed metric and seed.
4. Keep it only when it is feasible and its score beats the best so far.
5. Otherwise discard it and record the reason.
6. Log every iteration to `ledger.jsonl`.
7. Repeat for the fixed number of iterations. Never stop to ask.

## Output format

The ledger is JSON Lines. One line per experiment:

```json
{"iteration": 7, "kept": true, "feasible": true, "score": 4803.7,
 "accuracy": 1.0, "verify_passed": true, "reason": "kept: new best",
 "spec": {...}, "ppa": {...}}
```

## Notes

- The proposer is a heuristic mutator and runs fully offline for free.
  There is no paid API and no LLM backend.
- Simplicity criterion (from autoresearch): all else equal, a simpler
  design with the same score is better.
