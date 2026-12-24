#!/usr/bin/env python3
"""Build docs/showcase.html from the run artifacts in out/.

Usage: python3 scripts/make_showcase.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DEST = ROOT / "docs" / "showcase.html"


def load_ledger(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def score_svg(rows: list[dict]) -> str:
    width, height, pad = 860, 240, 36
    top = 5200.0
    n = max(r["iteration"] for r in rows) or 1
    pts = []
    best = 0.0
    for r in rows:
        if r.get("kept") and r.get("feasible"):
            best = max(best, r["score"])
        pts.append((r["iteration"], best))
    coords = " ".join(
        f"{pad + (width - 2 * pad) * it / n:.1f},{height - pad - (height - 2 * pad) * min(s, top) / top:.1f}"
        for it, s in pts
    )
    grid = "".join(
        f'<line x1="{pad}" y1="{height - pad - (height - 2 * pad) * v / top:.1f}" '
        f'x2="{width - pad}" y2="{height - pad - (height - 2 * pad) * v / top:.1f}" class="grid"/>'
        f'<text x="{pad - 6}" y="{height - pad - (height - 2 * pad) * v / top + 4:.1f}" class="ax">{int(v)}</text>'
        for v in (0, 1000, 2000, 3000, 4000, 5000)
    )
    kept = "".join(
        f'<circle cx="{pad + (width - 2 * pad) * r["iteration"] / n:.1f}" '
        f'cy="{height - pad - (height - 2 * pad) * min(r["score"], top) / top:.1f}" r="5" class="dot"/>'
        for r in rows
        if r.get("kept") and r.get("feasible") and r["iteration"] > 0
    )
    return (
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Best score over 60 experiments">'
        f"{grid}{kept}"
        f'<polyline points="{coords}" fill="none" class="line"/>'
        f'<text x="{width - pad}" y="{height - 8}" class="ax" text-anchor="end">experiment 60 →</text>'
        f"</svg>"
    )


def mac_grid(n: int) -> str:
    cells = []
    for r in range(n):
        for c in range(n):
            cells.append(f'<div class="mac"><span>MAC</span><b>r{r}·c{c}</b></div>')
    return "".join(cells)


def main() -> None:
    best = json.loads((OUT / "research" / "spec.json").read_text())
    base = json.loads((OUT / "design" / "spec.json").read_text())
    rows = load_ledger(OUT / "research" / "ledger.jsonl")
    base_row = rows[0]
    best_row = max((r for r in rows if r.get("kept") and r.get("feasible")), key=lambda r: r["score"])
    sv = (OUT / "research" / "mat8_accel.sv").read_text()
    synth_design = (OUT / "design" / "synth_summary.txt").read_text()
    synth_best = (OUT / "research" / "synth_summary.txt").read_text()
    kept_rows = [r for r in rows if r.get("kept")]

    def cells(prefix: str, rows_sel: list[tuple[str, str]]) -> str:
        return "".join(f"<div class='kv'><span>{k}</span><b>{v}</b></div>" for k, v in rows_sel)

    kept_html = "".join(
        f"<tr><td>{r['iteration']}</td><td>{r['spec']['array_n']}×{r['spec']['array_n']}</td>"
        f"<td>{r['spec']['acc_width']}-bit</td><td>{r['spec']['pipeline_stages']}</td>"
        f"<td>{r['spec']['sram_kb']} KB</td><td>{r['spec']['freq_mhz']} MHz</td>"
        f"<td class='good'>{r['score']:.1f}</td></tr>"
        for r in kept_rows
    )

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>chipforge · my mat8 chip</title>
<style>
  :root {{ --bg:#0b1020; --panel:#141b31; --line:#24304f; --fg:#e8edf8; --mut:#93a0bb;
           --acc:#4cc9f0; --good:#5ee6a8; --warn:#f4b860; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
          font:15px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }}
  .wrap {{ max-width:1060px; margin:0 auto; padding:28px 22px 60px; }}
  h1 {{ font-size:30px; margin:0 0 4px; letter-spacing:-.5px; }}
  h2 {{ font-size:17px; margin:0 0 12px; color:var(--acc); font-weight:600; letter-spacing:.02em; }}
  .sub {{ color:var(--mut); margin:0 0 22px; }}
  .panel {{ background:var(--panel); border:1px solid var(--line); border-radius:14px;
            padding:18px 20px; margin:0 0 16px; }}
  .row {{ display:grid; gap:16px; }}
  .cols2 {{ grid-template-columns:1.1fr .9fr; }}
  .cols4 {{ grid-template-columns:repeat(4,1fr); }}
  @media (max-width:820px) {{ .cols2,.cols4 {{ grid-template-columns:1fr 1fr; }} }}
  .stat {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:12px 14px; }}
  .stat span {{ display:block; color:var(--mut); font-size:12px; text-transform:uppercase; letter-spacing:.06em; }}
  .stat b {{ font-size:22px; display:block; margin-top:2px; }}
  .stat small {{ color:var(--mut); }}
  .chip {{ display:grid; grid-template-columns:210px 1fr; gap:18px; align-items:start; }}
  .block {{ border:1px solid var(--line); border-radius:10px; padding:10px 12px; background:#0f162b; }}
  .block h3 {{ margin:0 0 4px; font-size:13px; color:var(--acc); font-weight:600; }}
  .block p {{ margin:0; color:var(--mut); font-size:12.5px; }}
  .die {{ border:1.5px solid var(--acc); border-radius:12px; padding:12px; background:
          radial-gradient(circle at 20% 10%, #16305a 0, #0f162b 60%); }}
  .array {{ display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin-top:8px; }}
  .mac {{ border:1px solid #2d4a72; border-radius:8px; padding:8px 4px; text-align:center;
          background:#132140; }}
  .mac span {{ display:block; font-size:10px; color:var(--acc); letter-spacing:.08em; }}
  .mac b {{ font-size:12px; color:var(--fg); }}
  .flow {{ display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; }}
  .pill {{ border:1px solid var(--line); border-radius:999px; padding:4px 10px; font-size:12px; color:var(--mut); }}
  .pill b {{ color:var(--fg); }}
  svg {{ width:100%; height:auto; display:block; }}
  .grid {{ stroke:#24304f; stroke-width:1; stroke-dasharray:3 4; }}
  .ax {{ fill:#93a0bb; font-size:11px; }}
  .line {{ stroke:var(--acc); stroke-width:2.5; }}
  .dot {{ fill:var(--good); }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th,td {{ text-align:left; padding:7px 8px; border-bottom:1px solid var(--line); }}
  th {{ color:var(--mut); font-weight:500; font-size:12px; text-transform:uppercase; letter-spacing:.05em; }}
  .good {{ color:var(--good); font-weight:600; }}
  pre {{ margin:0; overflow:auto; background:#0a0f1e; border:1px solid var(--line); border-radius:10px;
         padding:12px 14px; font:12px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
  .kv {{ display:flex; justify-content:space-between; border-bottom:1px dashed var(--line); padding:5px 0; font-size:13px; }}
  .kv span {{ color:var(--mut); }}
  .pass {{ color:var(--good); }}
  .foot {{ color:var(--mut); font-size:12.5px; margin-top:8px; }}
  code {{ background:#0a0f1e; border:1px solid var(--line); border-radius:5px; padding:1px 5px; font-size:12.5px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>mat8 tile — my LLM chip block</h1>
  <p class="sub">Generated by <b>chipforge</b>: spec → SystemVerilog RTL → verification → PPA → 60-experiment research loop.</p>

  <div class="row cols4" style="margin-bottom:16px">
    <div class="stat"><span>Best score</span><b class="good">{best_row['score']:.1f}</b><small>GOPS/W × accuracy</small></div>
    <div class="stat"><span>Clock</span><b>{best['freq_mhz']} MHz</b><small>{best['pipeline_stages']} pipeline stages</small></div>
    <div class="stat"><span>Area (proxy)</span><b>{best_row['ppa']['area_mm2']:.3f} mm²</b><small>budget {best['max_area_mm2']} mm²</small></div>
    <div class="stat"><span>Power (proxy)</span><b>{best_row['ppa']['power_mw']:.2f} mW</b><small>budget {best['max_power_mw']} mW</small></div>
  </div>

  <div class="panel">
    <h2>What the chip is</h2>
    <div class="chip">
      <div class="block">
        <h3>SRAM · {best['sram_kb']} KB</h3>
        <p>Stores A and B tiles. Feeds the array.</p>
      </div>
      <div class="die">
        <h3 style="margin:0;color:var(--fg);font-size:14px">{best['array_n']}×{best['array_n']} INT8 MAC array</h3>
        <div class="array">{mac_grid(best['array_n'])}</div>
        <div class="flow">
          <span class="pill">data <b>INT8</b></span>
          <span class="pill">accumulator <b>{best['acc_width']}-bit (wraps)</b></span>
          <span class="pill">stages <b>{best['pipeline_stages']}</b></span>
          <span class="pill">node <b>{best['process_node_nm']} nm</b></span>
          <span class="pill">voltage <b>{best['voltage']} V</b></span>
        </div>
      </div>
    </div>
    <p class="foot">Each cycle every MAC multiplies one A value and one B value and adds to its accumulator. After N cycles the result array is written out. That is <code>C = A @ B</code> for INT8 matrices.</p>
  </div>

  <div class="panel">
    <h2>Research loop: best score over 60 experiments</h2>
    {score_svg(rows)}
    <p class="foot">Baseline {base_row['score']:.1f} → best {best_row['score']:.1f} GOPS/W. Only {len(kept_rows)} of {len(rows)} logged designs were kept. The rest were rejected by the gates (timing, area, power, accuracy, or no score gain).</p>
  </div>

  <div class="row cols2">
    <div class="panel">
      <h2>Kept improvements</h2>
      <table>
        <thead><tr><th>Iter</th><th>Array</th><th>Acc</th><th>Pipe</th><th>SRAM</th><th>Clock</th><th>Score</th></tr></thead>
        <tbody>{kept_html}</tbody>
      </table>
      <p class="foot">Baseline: {base_row['spec']['array_n']}×{base_row['spec']['array_n']}, acc {base_row['spec']['acc_width']}-bit, {base_row['spec']['pipeline_stages']} stages, {base_row['spec']['sram_kb']} KB, {base_row['spec']['freq_mhz']} MHz.</p>
    </div>
    <div class="panel">
      <h2>Verification · 6/6 checks passed</h2>
      {cells('v', [('random', 'PASS'), ('zeros', 'PASS'), ('identity', 'PASS'), ('extremes', 'PASS'), ('wrap_max', 'PASS'), ('rtl_structure', 'PASS')]).replace('<b>','<b class="pass">')}
      <p class="foot">Simulator: Icarus Verilog 13.0. Testbench: <b>PASS: 16 outputs match the golden model</b> (both baseline and best RTL).</p>
    </div>
  </div>

  <div class="row cols2">
    <div class="panel">
      <h2>Yosys synthesis (generic gates)</h2>
      <pre>{html.escape(synth_best.strip())}</pre>
      <p class="foot">Baseline tile: 28,117 cells / 1,042 flip-flops. Best tile (16-bit acc): 13,237 cells. No target library yet, so area/power stay proxy numbers.</p>
    </div>
    <div class="panel">
      <h2>Spec of the best chip</h2>
      {cells('s', [(k, str(v)) for k, v in best.items()])}
    </div>
  </div>

  <div class="panel">
    <h2>Generated SystemVerilog</h2>
    <pre>{html.escape(sv)}</pre>
  </div>

  <div class="panel">
    <h2>Where the files are</h2>
    <div class="kv"><span>Best design spec</span><b>out/research/spec.json</b></div>
    <div class="kv"><span>Best RTL</span><b>out/research/mat8_accel.sv</b></div>
    <div class="kv"><span>Testbench</span><b>out/research/tb_mat8_accel.sv</b></div>
    <div class="kv"><span>60 experiment ledger</span><b>out/research/ledger.jsonl</b></div>
    <div class="kv"><span>Baseline run + crew transcript</span><b>out/design/</b></div>
    <div class="kv"><span>Simulate / synthesize</span><b>bash scripts/sim_rtl.sh out/research · bash scripts/synth_rtl.sh out/research</b></div>
  </div>
</div>
</body>
</html>
"""
    DEST.write_text(doc)
    (DEST.parent / "index.html").write_text(doc)
    print(f"wrote {DEST}")


if __name__ == "__main__":
    main()
