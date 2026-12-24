"""Tool schemas (tool-use format, claude-cookbooks pattern) and handlers for chip design."""

from __future__ import annotations

from typing import Any, Callable

from ..autoresearch.loop import run_autoresearch
from ..crew.crew_runner import suggest_proposals
from ..design.ppa import estimate_ppa
from ..evaluate import evaluate
from ..specs import ChipSpec, spec_from_idea

TOOLS: list[dict[str, Any]] = [
    {
        "name": "propose_spec",
        "description": "Turn a plain-text chip idea into a starter ChipSpec and evaluate it.",
        "input_schema": {
            "type": "object",
            "properties": {"idea": {"type": "string", "description": "The chip design idea."}},
            "required": ["idea"],
        },
    },
    {
        "name": "run_verification",
        "description": "Run the golden-model and RTL-structure checks for a spec.",
        "input_schema": {
            "type": "object",
            "properties": {"spec": {"type": "object", "description": "A ChipSpec as JSON."}},
            "required": ["spec"],
        },
    },
    {
        "name": "estimate_ppa",
        "description": "Return the area, power, performance and GOPS/W proxy for a spec.",
        "input_schema": {
            "type": "object",
            "properties": {"spec": {"type": "object", "description": "A ChipSpec as JSON."}},
            "required": ["spec"],
        },
    },
    {
        "name": "run_autoresearch",
        "description": "Run the bounded improvement loop from a spec and return the best design.",
        "input_schema": {
            "type": "object",
            "properties": {
                "spec": {"type": "object", "description": "A ChipSpec as JSON."},
                "iterations": {"type": "integer", "description": "Number of experiments."},
                "seed": {"type": "integer", "description": "Random seed."},
            },
            "required": ["spec"],
        },
    },
    {
        "name": "suggest_optimizations",
        "description": "Return concrete next steps for a spec based on its evaluation.",
        "input_schema": {
            "type": "object",
            "properties": {"spec": {"type": "object", "description": "A ChipSpec as JSON."}},
            "required": ["spec"],
        },
    },
]


def _handler_propose_spec(inp: dict[str, Any]) -> dict[str, Any]:
    spec = spec_from_idea(str(inp.get("idea", "")))
    ev = evaluate(spec)
    return {"spec": spec.to_dict(), "evaluation": ev.to_dict()}


def _handler_run_verification(inp: dict[str, Any]) -> dict[str, Any]:
    spec = ChipSpec.from_dict(inp.get("spec", {}))
    ev = evaluate(spec)
    return {
        "verify_passed": ev.verify_passed,
        "accuracy": round(ev.accuracy, 5),
        "checks": ev.verify.to_dict()["checks"],
    }


def _handler_estimate_ppa(inp: dict[str, Any]) -> dict[str, Any]:
    spec = ChipSpec.from_dict(inp.get("spec", {}))
    return estimate_ppa(spec).to_dict()


def _handler_run_autoresearch(inp: dict[str, Any]) -> dict[str, Any]:
    spec = ChipSpec.from_dict(inp.get("spec", {}))
    iterations = int(inp.get("iterations", 25))
    seed = int(inp.get("seed", 0))
    res = run_autoresearch(spec, iterations=iterations, seed=seed)
    return {
        "best_spec": res.best_spec.to_dict(),
        "best_score": round(res.best_eval.score, 2),
        "baseline_score": round(res.baseline.score, 2),
        "kept": len(res.kept),
        "iterations": iterations,
        "best_evaluation": res.best_eval.to_dict(),
    }


def _handler_suggest_optimizations(inp: dict[str, Any]) -> dict[str, Any]:
    spec = ChipSpec.from_dict(inp.get("spec", {}))
    ev = evaluate(spec)
    return {"feasible": ev.feasible, "proposals": suggest_proposals(spec, ev)}


_HANDLERS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "propose_spec": _handler_propose_spec,
    "run_verification": _handler_run_verification,
    "estimate_ppa": _handler_estimate_ppa,
    "run_autoresearch": _handler_run_autoresearch,
    "suggest_optimizations": _handler_suggest_optimizations,
}


def run_tool(name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    handler = _HANDLERS.get(name)
    if handler is None:
        return {"error": f"unknown tool: {name}"}
    try:
        return handler(tool_input or {})
    except Exception as exc:  # keep the agent loop alive
        return {"error": f"{type(exc).__name__}: {exc}"}
