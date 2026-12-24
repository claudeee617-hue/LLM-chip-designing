"""Command line for chipforge.

    python -m chipforge design   [--idea TEXT] [--out out/design]
    python -m chipforge research [--iters 60] [--seed 0] [--out out/research]
    python -m chipforge verify   [--spec out/design/spec.json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .artifacts import write_design_artifacts
from .autoresearch.loop import run_autoresearch
from .crew.crew_runner import run_crew
from .evaluate import evaluate
from .specs import ChipSpec, baseline_spec


def _load_spec(path: str | None) -> ChipSpec:
    if not path:
        return baseline_spec()
    return ChipSpec.from_dict(json.loads(Path(path).read_text()))


def cmd_design(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = run_crew(args.idea, out_dir=out)
    ev = evaluate(result.spec)

    lines = [
        "# chipforge design report",
        "",
        f"Idea: {args.idea}",
        f"Crew mode: {result.mode}",
        "",
        "## Spec",
        "```json",
        json.dumps(result.spec.to_dict(), indent=2),
        "```",
        "",
        "## Verification",
        ev.verify.summary(),
        "",
        "## PPA proxy",
        f"- Area: {ev.ppa.area_mm2:.3f} mm2 (budget {result.spec.max_area_mm2})",
        f"- Power: {ev.ppa.power_mw:.2f} mW (budget {result.spec.max_power_mw})",
        f"- Peak: {ev.ppa.peak_gops:.1f} GOPS",
        f"- Effective: {ev.ppa.effective_gops:.1f} GOPS",
        f"- Utilization: {ev.ppa.utilization:.3f}",
        f"- Score: {ev.score:.1f} GOPS/W effective",
        f"- Feasible: {ev.feasible}",
        "",
        "## Next steps",
    ]
    lines.extend(f"- {p}" for p in result.proposals)
    (out / "report.md").write_text("\n".join(lines) + "\n")
    (out / "crew_transcript.json").write_text(json.dumps(result.transcript, indent=2) + "\n")

    print(f"design written to {out}")
    print(f"verification: {ev.verify.summary()}")
    print(
        f"score: {ev.score:.1f} GOPS/W | area {ev.ppa.area_mm2:.3f} mm2 | "
        f"power {ev.ppa.power_mw:.2f} mW | feasible {ev.feasible}"
    )
    for p in result.proposals:
        print(f"  next: {p}")
    return 0


def cmd_research(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ledger = out / "ledger.jsonl"
    if ledger.exists():
        ledger.unlink()

    start = _load_spec(args.spec)
    result = run_autoresearch(start, iterations=args.iters, seed=args.seed, ledger_path=ledger)
    artifacts = write_design_artifacts(result.best_spec, out)

    improved = [
        r for r in result.records if r.get("kept") and r.get("iteration", 0) > 0
    ]
    lines = [
        "# chipforge research report",
        "",
        f"Iterations: {args.iters} | seed: {args.seed}",
        f"Baseline score: {result.baseline.score:.1f} GOPS/W",
        f"Best score: {result.best_eval.score:.1f} GOPS/W",
        f"Kept improvements: {len(improved)}",
        "",
        "## Best spec",
        "```json",
        json.dumps(result.best_spec.to_dict(), indent=2),
        "```",
        "",
        "## Improvements kept",
    ]
    for r in improved:
        lines.append(
            f"- iter {r['iteration']}: {r['score']} GOPS/W  "
            f"(N={r['spec']['array_n']}, acc={r['spec']['acc_width']}, "
            f"pipe={r['spec']['pipeline_stages']}, sram={r['spec']['sram_kb']} KB, "
            f"freq={r['spec']['freq_mhz']} MHz)"
        )
    (out / "summary.md").write_text("\n".join(lines) + "\n")

    print(f"research written to {out}")
    print(f"baseline: {result.baseline.score:.1f} GOPS/W")
    print(f"best:     {result.best_eval.score:.1f} GOPS/W  ({len(improved)} improvements kept)")
    print(f"best spec: {artifacts['spec']}")
    print(f"ledger:    {ledger}")
    print(
        f"best design: {result.best_spec.array_n}x{result.best_spec.array_n} array, "
        f"acc {result.best_spec.acc_width}-bit, {result.best_spec.pipeline_stages} stages, "
        f"{result.best_spec.sram_kb} KB SRAM, {result.best_spec.freq_mhz} MHz"
    )
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    spec = _load_spec(args.spec)
    ev = evaluate(spec)
    print(f"verification: {ev.verify.summary()}")
    for check in ev.verify.checks:
        mark = "PASS" if check.passed else "FAIL"
        print(f"  [{mark}] {check.name}: {check.detail}")
    print(f"accuracy: {ev.accuracy:.4f} (gate {spec.min_accuracy})")
    print(f"feasible: {ev.feasible}")
    for reason in ev.reasons:
        print(f"  reason: {reason}")
    return 0 if ev.feasible else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chipforge",
        description="AI pipeline that designs and optimizes an INT8 matrix-multiply accelerator.",
    )
    sub = parser.add_subparsers(dest="command")

    p_design = sub.add_parser("design", help="Run the crew to produce a first design.")
    p_design.add_argument(
        "--idea",
        default="Design an INT8 matrix-multiply accelerator tile for LLM inference.",
    )
    p_design.add_argument("--out", default="out/design")
    p_design.set_defaults(func=cmd_design)

    p_research = sub.add_parser("research", help="Run the bounded autoresearch loop.")
    p_research.add_argument("--iters", type=int, default=60)
    p_research.add_argument("--seed", type=int, default=0)
    p_research.add_argument("--spec", default=None, help="Start spec JSON (default: baseline).")
    p_research.add_argument("--out", default="out/research")
    p_research.set_defaults(func=cmd_research)

    p_verify = sub.add_parser("verify", help="Verify and evaluate one spec.")
    p_verify.add_argument("--spec", default=None)
    p_verify.set_defaults(func=cmd_verify)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
