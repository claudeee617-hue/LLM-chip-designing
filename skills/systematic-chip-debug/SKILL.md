---
name: systematic-chip-debug
description: "Use when a verification check fails or a design is infeasible. Find the root cause before you change any number."
---

# Systematic Chip Debug

No fix without a root cause you can name in one sentence.

## Phases

1. **Reproduce.** Save the failing spec and run:

       python3 -m chipforge verify --spec <spec.json>

2. **Read the evidence.** Look at the exact check name, the first mismatch
   index, got vs expected, and the accuracy value.
3. **Form one hypothesis.** Examples:
   - "acc_width 16 wraps at output 37 because the exact sum is 40000."
   - "Clock 1200 MHz exceeds the limit for 1 pipeline stage."
   - "Area is over budget because sram_kb grew with array_n^2."
4. **Test the hypothesis.** Change one knob or one line. Re-run.
5. **Fix the cause, not the symptom.** Never raise a budget or loosen a
   gate to hide a failure.
6. **Add a regression check** if the failure was not covered.

## After three failed fixes

Stop. Re-read `model.py`, `ppa.py`, and `verify.py` from the top. Check the
units (MHz vs Hz, KB vs bits, mW vs W). Write down what you now believe
and what you still do not know.
