---
name: rtl-test-first
description: "Use before writing or changing RTL or the golden model. Write the failing check first, then the smallest design change that passes."
---

# RTL Test-First

Core rule: no hardware or model change without a failing check first.

## Steps

1. **Write the check.** Add a check to `chipforge/design/verify.py` or a
   test in `tests/` that shows the behavior you want. Name the production
   change that would make it fail.
2. **Watch it fail.** Run it:

       python3 -m pytest -q
       python3 -m chipforge verify --spec <spec.json>

   Read the failure. It must fail because the behavior is missing, not
   because of a typo.
3. **Make the smallest change** to `model.py` or `rtl.py` that passes.
4. **Watch it pass**, and run the whole suite. A green run of one test is
   not a green suite.
5. **Refactor** only after green. Do not add features.

## Golden model vs RTL

- The golden model (`model.py`) is the verification source of truth.
- The generated SystemVerilog must use the same wrap rule.
- The testbench (`tb_mat8_accel.sv`) carries golden vectors so you can run
  the same check on the RTL in any simulator.

## Red flags

- "I will add the test after." Then it passes immediately and proves nothing.
- Changing the expected value to match the output.
- Deleting a failing check.
