---
name: chip-design-review
description: "Use before you report a design as done. Check the evidence, the numbers, and the limits with fresh output."
---

# Chip Design Review

Never say a design is done, fixed, or better without fresh evidence.

## Checklist

- [ ] `python3 -m pytest -q` passes. You ran it and read the output.
- [ ] `python3 -m chipforge verify --spec <spec.json>` passes 6/6 checks.
- [ ] Accuracy is at or above the gate.
- [ ] Area, power, and timing are all inside budget.
- [ ] The score is compared to the baseline at the same seed.
- [ ] The ledger has one line per iteration.
- [ ] Claimed numbers match the report file. Copy, do not retype.
- [ ] Limits are named: the PPA model is a proxy, not a sign-off flow.
- [ ] The RTL was not simulated here unless a simulator was actually run.

## Report format

Lead with what changed. Then give the measured numbers. Then name what you
did not check. A UI or RTL artifact you did not simulate is unverified.
