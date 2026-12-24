---
name: ppa-autoresearch
description: "Use to run or extend the bounded design-improvement loop. One metric, one seed, keep only real wins."
---

# PPA Autoresearch

This encodes the karpathy/autoresearch contract for chip design.

## Fixed parts (do not touch to gain score)

- The metric: `score = effective_GOPS_per_Watt * accuracy`.
- The gates: verification, accuracy, area, power, timing.
- The seed: every candidate is measured on the same inputs.
- The ledger: every iteration is logged, kept or not.

## Loop

1. Run the baseline. Log it as iteration 0.
2. Propose one candidate. The offline mutator uses single-knob moves plus
   balanced presets (size matched to SRAM, clock at the timing limit).
3. Evaluate. Keep only a feasible candidate that beats the best score.
4. Log the reason for every decision.
5. Repeat for the fixed iteration count. Do not stop to ask.

## Commands

    python3 -m chipforge research --iters 60 --seed 0 --out out/research
    python3 -m chipforge verify --spec out/research/spec.json
    cat out/research/summary.md

## Rules

- Prefer a simpler design when scores are equal.
- Never edit `evaluate.py`, `verify.py`, or `ppa.py` during a run.
- If you change the evaluation, re-run the baseline. Old scores are then
  not comparable.
