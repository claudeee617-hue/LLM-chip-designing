---
name: chip-design-brainstorm
description: "Use before designing or changing a chip. Turns a loose idea into an approved one-page design with targets, gates, and non-goals."
---

# Chip Design Brainstorm

Use this before any chip design work: a new accelerator, a new block, or a
change to an existing spec. The goal is to agree on what "good" means
before any RTL is written.

## Steps

1. **Read the context.** Open `program.md`, `specs.py`, and the current
   `spec.json` if one exists. Never ask what the repo already answers.
2. **Restate the idea** in one paragraph: what the block does, which
   workload it serves, and why it matters.
3. **Name the targets.** Throughput (GOPS), efficiency (GOPS/W), area,
   power, accuracy gate, and clock. Compare each to the current design.
4. **Name the gates.** Correctness checks, accuracy gate, area/power
   budgets, timing limit. These come from `ChipSpec` fields.
5. **Name the non-goals.** Say what this version does not do (for example:
   no int4, no multi-tile, no SRAM banking).
6. **List 2-3 approaches** with trade-offs and pick one, with a reason.
7. **Write the design doc** to `docs/design/<topic>.md` and get a yes
   before building.

## Red flags

- Writing RTL before the targets are written down.
- A target with no number.
- Quietly changing a gate to make a design pass.
