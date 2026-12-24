# Roadmap — what to do next

The pipeline works offline today. The numbers are a **proxy** (a model),
not silicon results. These steps make the project real, in order.

## Step 1 — Publish the repo

Push the local commit to GitHub and open the repo page to check the README.

```bash
git push -u origin main
```

Status: DONE. Pushed through the GitHub app integration (local git push was
not possible: the sandbox token has no write scope).

## Step 2 — Simulate the generated RTL

Status: DONE. Ran with Icarus Verilog 13.0 (`iverilog -g2012`):

```bash
bash scripts/sim_rtl.sh out/design    # PASS: 16 outputs match the golden model
bash scripts/sim_rtl.sh out/research  # PASS: 16 outputs match the golden model
```

The first run failed (16 mismatches). Root cause: `c_mem` copied the
accumulator one cycle before the last product was added. Fixed in
`chipforge/design/rtl.py`. Ports now use packed arrays so Yosys can read
the RTL too.

## Step 3 — Replace the PPA proxy with real numbers

Status: PARTLY DONE.

- Done: Yosys synthesis works (`scripts/synth_rtl.sh out/design`).
  The 4x4 / 32-bit baseline maps to **28,117 generic cells**, 1,042
  flip-flops. Results are saved in `out/design/synth_summary.txt` and
  `out/research/synth_summary.txt`.
- Not done: real area/power/timing numbers. Those need a standard-cell
  library (for example Sky130 or a 7nm PDK) and a place-and-route flow
  (OpenROAD). Without a library the cell count cannot be turned into mm2
  or mW. The PPA model in `chipforge/design/ppa.py` is still a proxy.

## Step 4 — Live AI paths (REMOVED)

Status: REMOVED by request. The Anthropic/Claude API is paid, so its code
and docs are gone. CrewAI is free as a library, but a real crewAI run
still needs a model provider. chipforge keeps the crewAI role pattern and
runs it as free deterministic steps. No API key is needed anywhere.

## Step 5 — Post on LinkedIn

Status: DRAFT READY. `docs/linkedin_post.md` has the text, now with the
simulation PASS and the Yosys cell count. Posting needs your LinkedIn
account — copy the draft and post it yourself.

## Step 6 — Next design work (after the post)

Status: NOT STARTED (it is later work). Options:

- Try larger arrays (8x8, 16x16) and systolic dataflow in `chipforge/design/rtl.py`.
- Add a memory hierarchy model (scratchpad vs SRAM vs DRAM).
- Add sparsity or lower-bit modes (INT4) to the spec space.
- Add a CI job that runs `pytest` and RTL simulation on every push.

## Order and time

| Step | What | Rough time |
|------|------|------------|
| 1 | Push | 2 min |
| 2 | RTL simulation | 30–60 min |
| 3 | Yosys synthesis + calibrate PPA | 2–4 h |
| 4 | Live AI paths | removed (paid API) |
| 5 | LinkedIn post | 30 min |
| 6 | New design features | later |
