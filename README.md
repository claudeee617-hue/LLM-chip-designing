# chipforge — LLM chip design with AI agents

**An AI pipeline that designs and optimizes an LLM-chip building block:
an INT8 matrix-multiply accelerator (`mat8`).**

It takes a plain-text idea, produces a design spec, generates SystemVerilog
RTL plus a self-checking testbench, verifies a bit-accurate golden model,
estimates power/performance/area, and then runs a bounded autonomous loop
that improves the design. Everything runs offline for free. It uses no
paid API and needs no key.

## Repos used (and how)

| Repo | How chipforge uses it |
|------|-----------------------|
| [obra/superpowers](https://github.com/obra/superpowers) | Five agent skills in `skills/` in the same `SKILL.md` format: brainstorm the spec, test-first RTL, systematic debug, PPA autoresearch, review before done. |
| [karpathy/autoresearch](https://github.com/karpathy/autoresearch) | `program.md` is the human contract. `chipforge/autoresearch/loop.py` is the bounded loop: fixed metric, fixed seed, keep only real wins, log every experiment to a ledger. |
| [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | `chipforge/crew/crew_runner.py` runs a role squad: Spec Writer → RTL Designer → Verification Engineer → PPA Analyst → Research Optimizer. It borrows the crewAI role pattern only; the roles run as deterministic free Python steps, with no LLM backend. |
| [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | `chipforge/cookbook/` has tool-use schemas and a deterministic tool-use agent loop (calculator-tool pattern). `notebooks/` has two runnable notebooks: tool use and evals. |

## Quick start

```bash
# Run the crew: design + verify + PPA + next steps
python3 -m chipforge design --out out/design

# Run the bounded research loop (default 60 iterations)
python3 -m chipforge research --iters 60 --seed 0 --out out/research

# Verify one spec
python3 -m chipforge verify --spec out/research/spec.json

# Tests
python3 -m pytest -q
```

No dependencies are needed for the core. Optional: `pytest` for tests,
`jupyter` only to open the notebooks.

## What it produces

`design` writes:

- `spec.json` — the full design point
- `mat8_accel.sv` — generated SystemVerilog (parameterized NxN INT8 MAC array)
- `tb_mat8_accel.sv` — self-checking testbench with golden vectors
- `report.md` — verification, PPA, feasibility, and next steps
- `crew_transcript.json` — what each role said

`research` writes:

- `ledger.jsonl` — one JSON line per experiment (kept or discarded, with reason)
- `spec.json`, `mat8_accel.sv`, `tb_mat8_accel.sv` for the best design
- `summary.md` — baseline vs best and every kept improvement

## Example result

From `python3 -m chipforge research --iters 60 --seed 0`:

| | score (GOPS/W) | design |
|---|---|---|
| baseline | 2227.5 | 4x4, acc 32-bit, 2 stages, 64 KB SRAM, 600 MHz |
| best | 4803.7 | 4x4, acc 16-bit, 4 stages, 64 KB SRAM, 1200 MHz |

The loop kept 3 improvements (60 experiments). Score = effective GOPS per
watt × accuracy; a design is kept only when it passes verification, the
accuracy gate, and the area/power/timing budgets.

## The metric and the gates

- **Golden model**: `C = A @ B`, INT8 inputs, accumulator wraps at `acc_width`
  bits (two's-complement). `model.py` and an independent `reference` check
  each other; the generated RTL uses the same wrap rule.
- **Verification** (6 checks): random, zeros, identity, extremes, wrap-max,
  and RTL structure.
- **Accuracy**: agreement with exact int32 math. Low `acc_width` loses here.
- **PPA proxy** (`ppa.py`): analytical area, power, peak GOPS, utilization,
  GOPS/W, and a timing limit from array size and pipeline stages.
- **Score** = `effective_GOPS_per_Watt * accuracy`. Higher is better.

## Next steps

See [ROADMAP.md](ROADMAP.md). It has the next process: push, RTL
simulation (`scripts/sim_rtl.sh`), Yosys PPA calibration, and the
LinkedIn post draft in `docs/linkedin_post.md`.

## Honest limits

- The PPA model is an analytical **proxy**, not a synthesis or sign-off flow.
  Tune its constants in `chipforge/design/ppa.py` against real numbers.
- The generated SystemVerilog is behavioral and synthesize-oriented. It is
  simulated with Icarus Verilog (`scripts/sim_rtl.sh`): `PASS: 16 outputs
  match the golden model` for both `out/design` and `out/research`. Yosys
  reads it and maps the 4x4 baseline to about 28k generic cells
  (`scripts/synth_rtl.sh`). The PPA numbers are still a proxy; real area,
  power and timing need a standard-cell library and place-and-route.
- There is no paid API and no LLM backend. The crew and the tool agent
  use deterministic offline steps for the spec, proposals, and mutations.
  The crewAI library is free, but a real crewAI run needs a model
  provider. That path was removed on request, so the project stays free.

## Project layout

```
chipforge/
  specs.py                 ChipSpec: the design parameter space
  evaluate.py              the fixed metric + feasibility gates
  design/
    model.py               bit-accurate golden model + reference
    rtl.py                 SystemVerilog + testbench generator
    verify.py              six correctness checks
    ppa.py                 analytical PPA proxy
  autoresearch/
    loop.py                propose / evaluate / keep / discard
    ledger.py              JSONL experiment ledger
  crew/crew_runner.py      role squad (crewAI role pattern, offline)
  llm/provider.py          offline-only client (no paid API)
  cookbook/
    tools.py               tool-use schemas + handlers
    agent.py               tool-use agent loop
  artifacts.py             write spec/RTL/testbench
  cli.py                   design / research / verify commands
skills/                    five superpowers-format agent skills
notebooks/                 tool-use notebook + autoresearch/evals notebook
scripts/                   RTL simulation and Yosys synthesis helpers
docs/                      LinkedIn post draft
program.md                 human contract for the research loop
tests/                     26 pytest tests
ROADMAP.md                 next steps and their status
```

## Credits

Built on the ideas and formats of
[obra/superpowers](https://github.com/obra/superpowers) (MIT),
[karpathy/autoresearch](https://github.com/karpathy/autoresearch) (MIT),
[crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) (MIT), and
[anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) (MIT).
chipforge is MIT licensed.
