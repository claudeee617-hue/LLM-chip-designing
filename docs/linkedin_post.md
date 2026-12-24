# LinkedIn post draft

I built chipforge — an AI pipeline that designs an LLM-chip building block
on its own.

It takes a plain idea: "an INT8 matrix-multiply accelerator for LLM inference".
Then it:

1. Turns the idea into a design spec (array size, accumulator width, pipeline
   depth, SRAM, clock).
2. Generates SystemVerilog RTL and a self-checking testbench.
3. Checks a bit-accurate golden model with 6 tests (random, zeros, identity,
   extremes, wrap, RTL structure).
4. Estimates area, power, and performance, and gates the design on accuracy
   and budgets.
5. Runs a bounded research loop: propose, test, keep only real wins, log
   every experiment.

Result after 60 experiments: score went from 2227.5 to 4803.7 GOPS/W
(4x4 array, 16-bit accumulator, 4 pipeline stages, 1200 MHz). Only 3 of 60
experiments were kept. The loop rejected the rest.

What I took from four open-source projects:

- obra/superpowers — agent skills as SKILL.md files
- karpathy/autoresearch — program.md + fixed metric + experiment ledger
- crewAI — a role crew: spec, RTL, verification, PPA, optimizer
- anthropics/claude-cookbooks — tool-use schemas, agent loop, notebooks

It runs fully offline and free — no API key, no paid model.

The RTL is simulated: Icarus Verilog, 16/16 outputs match the golden model.
Yosys synthesis: 28,117 generic cells, 1,042 flip-flops for the 4x4 tile.

Honest part: the area/power numbers are still an analytical proxy, not
sign-off silicon. Real PPA needs a standard-cell library and place-and-route.

Repo: https://github.com/claudeee617-hue/LLM-chip-designing

What would you improve first — the RTL, the PPA model, or the agent loop?

#LLM #ChipDesign #AI #Agents #SystemVerilog #OpenSource
