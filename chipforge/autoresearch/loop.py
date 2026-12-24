"""The autoresearch loop: propose, evaluate, keep or discard, log."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from ..design.ppa import max_feasible_freq
from ..evaluate import Evaluation, evaluate
from ..specs import (
    ACC_WIDTHS,
    ARRAY_SIZES,
    FREQ_MAX,
    FREQ_MIN,
    FREQ_STEP,
    PIPELINE_STAGES,
    SRAM_KB,
    ChipSpec,
)
from .ledger import append_record

Evaluator = Callable[[ChipSpec, int], Evaluation]


@dataclass
class IterationRecord:
    iteration: int
    spec: ChipSpec
    score: float
    feasible: bool
    kept: bool
    reason: str


@dataclass
class ResearchResult:
    best_spec: ChipSpec
    best_eval: Evaluation
    baseline: Evaluation
    records: list[dict]
    ledger_path: str | None = None

    @property
    def kept(self) -> list[dict]:
        return [r for r in self.records if r.get("kept") and r.get("iteration", 0) > 0]

    @property
    def improved(self) -> bool:
        return self.best_eval.feasible and (
            self.best_eval.score > self.baseline.score + 1e-9
        )


class HeuristicMutator:
    """Offline proposer: random single-knob moves plus balanced presets.

    A balanced preset picks a size, matches SRAM to it, uses a safe
    accumulator width, and sets the clock to the timing limit. That keeps
    the search from wasting iterations on infeasible points.
    """

    MUTABLE = ("array_n", "acc_width", "pipeline_stages", "sram_kb", "freq_mhz")

    def propose(self, spec: ChipSpec, rng: random.Random) -> ChipSpec:
        if rng.random() < 0.35:
            return self._balanced(spec, rng)
        knob = rng.choice(self.MUTABLE)
        if knob == "array_n":
            return spec.with_(array_n=rng.choice(ARRAY_SIZES))
        if knob == "acc_width":
            return spec.with_(acc_width=rng.choice(ACC_WIDTHS))
        if knob == "pipeline_stages":
            return spec.with_(pipeline_stages=rng.choice(PIPELINE_STAGES))
        if knob == "sram_kb":
            return spec.with_(sram_kb=rng.choice(SRAM_KB))
        return spec.with_(freq_mhz=rng.randrange(FREQ_MIN, FREQ_MAX + 1, FREQ_STEP))

    @staticmethod
    def _balanced(spec: ChipSpec, rng: random.Random) -> ChipSpec:
        n = rng.choice(ARRAY_SIZES)
        stages = rng.choice(PIPELINE_STAGES)
        needed = n * n * 4
        sram = next((s for s in SRAM_KB if s >= needed), SRAM_KB[-1])
        candidate = spec.with_(
            array_n=n,
            acc_width=32,
            pipeline_stages=stages,
            sram_kb=sram,
        )
        limit = max_feasible_freq(candidate)
        freq = int(limit // FREQ_STEP * FREQ_STEP)
        freq = max(FREQ_MIN, min(FREQ_MAX, freq))
        return candidate.with_(freq_mhz=freq)


def run_autoresearch(
    start_spec: ChipSpec,
    iterations: int = 40,
    seed: int = 0,
    mutator: HeuristicMutator | None = None,
    ledger_path: str | Path | None = None,
    evaluator: Evaluator = evaluate,
) -> ResearchResult:
    """Run `iterations` experiments from `start_spec`.

    The evaluation is deterministic for a fixed seed, so designs are
    compared on the same footing. The best feasible design is kept.
    """
    rng = random.Random(seed)
    mutator = mutator or HeuristicMutator()
    baseline_eval = evaluator(start_spec, seed)
    best = start_spec
    best_eval = baseline_eval
    records: list[dict] = []

    def log(record: dict) -> None:
        records.append(record)
        if ledger_path is not None:
            append_record(ledger_path, record)

    log(
        {
            "iteration": 0,
            "kept": True,
            "feasible": baseline_eval.feasible,
            "score": round(baseline_eval.score, 2),
            "accuracy": round(baseline_eval.accuracy, 5),
            "verify_passed": baseline_eval.verify_passed,
            "reason": "baseline",
            "spec": start_spec.to_dict(),
            "ppa": baseline_eval.ppa.to_dict(),
        }
    )

    for it in range(1, iterations + 1):
        candidate = mutator.propose(best, rng)
        if candidate == best:
            continue
        ev = evaluator(candidate, seed)
        improved = ev.feasible and (
            (not best_eval.feasible) or ev.score > best_eval.score + 1e-9
        )
        if improved:
            best, best_eval = candidate, ev
            reason = "kept: new best"
        elif not ev.feasible:
            reason = "infeasible: " + "; ".join(ev.reasons)
        else:
            reason = f"score {ev.score:.1f} <= best {best_eval.score:.1f}"
        log(
            {
                "iteration": it,
                "kept": improved,
                "feasible": ev.feasible,
                "score": round(ev.score, 2),
                "accuracy": round(ev.accuracy, 5),
                "verify_passed": ev.verify_passed,
                "reason": reason,
                "spec": candidate.to_dict(),
                "ppa": ev.ppa.to_dict(),
            }
        )

    return ResearchResult(
        best_spec=best,
        best_eval=best_eval,
        baseline=baseline_eval,
        records=records,
        ledger_path=str(ledger_path) if ledger_path is not None else None,
    )
