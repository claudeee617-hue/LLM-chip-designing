"""Tool-use agent loop, in the claude-cookbooks pattern.

The tool schemas and the tool loop follow the cookbook example, but the
tool choices are a fixed deterministic sequence. No API key and no paid
model are used, so the notebook and tests run free.
"""

from __future__ import annotations

from typing import Any

from .tools import TOOLS, run_tool

SYSTEM_PROMPT = (
    "You are chipforge, an AI chip-design agent. You design an INT8 "
    "matrix-multiply accelerator for LLM inference. Use the tools to turn "
    "the idea into a spec, check correctness, estimate PPA, run the bounded "
    "research loop, and report the best design with its GOPS/W and trade-offs. "
    "Be brief and concrete."
)


def run_agent(
    idea: str = "Design an INT8 matrix-multiply accelerator tile for LLM inference.",
    iterations: int = 25,
    max_steps: int = 8,
) -> dict[str, Any]:
    return _offline(idea, iterations)


def _offline(idea: str, iterations: int) -> dict[str, Any]:
    steps: list[dict[str, Any]] = []

    def call(name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
        out = run_tool(name, tool_input)
        steps.append({"tool": name, "input": tool_input, "output": out})
        return out

    spec = call("propose_spec", {"idea": idea})["spec"]
    call("estimate_ppa", {"spec": spec})
    call("run_verification", {"spec": spec})
    research = call("run_autoresearch", {"spec": spec, "iterations": iterations, "seed": 0})
    best = research["best_spec"]
    proposals = call("suggest_optimizations", {"spec": best})["proposals"]

    ev = research["best_evaluation"]
    report = _format_report(best, ev, proposals)
    return {
        "mode": "offline",
        "steps": steps,
        "report": report,
        "best_spec": best,
        "best_score": research["best_score"],
        "baseline_score": research["baseline_score"],
    }


def _format_report(spec: dict[str, Any], ev: dict[str, Any], proposals: list[str]) -> str:
    ppa = ev["ppa"]
    lines = [
        "chipforge design report",
        "=======================",
        f"Design: {spec['name']}  ({spec['array_n']}x{spec['array_n']} INT8 MAC array, acc {spec['acc_width']}-bit)",
        f"Clock: {spec['freq_mhz']} MHz at {spec['process_node_nm']} nm, {spec['voltage']} V",
        f"On-chip SRAM: {spec['sram_kb']} KB, pipeline stages: {spec['pipeline_stages']}",
        "",
        f"Verification: {'PASS' if ev['verify_passed'] else 'FAIL'} | accuracy: {ev['accuracy']}",
        f"Area: {ppa['area_mm2']} mm2 (budget {spec['max_area_mm2']})",
        f"Power: {ppa['power_mw']} mW (budget {spec['max_power_mw']})",
        f"Peak: {ppa['peak_gops']} GOPS | effective: {ppa['effective_gops']} GOPS | utilization: {ppa['utilization']}",
        f"Score: {ev['score']} GOPS/W effective",
        "",
        "Next steps:",
    ]
    lines.extend(f"- {p}" for p in proposals)
    return "\n".join(lines)
