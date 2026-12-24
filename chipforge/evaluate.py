"""One evaluation of a design point.

This is the fixed metric the autoresearch loop optimizes:

    score = effective_GOPS_per_Watt * accuracy

A design is feasible only when verification passes, accuracy meets the
gate, and the PPA proxy meets area, power and timing limits.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .design.model import exact_matmul, golden_matmul, random_matrix
from .design.ppa import PPAMetrics, estimate_ppa
from .design.verify import VerificationReport, verify_design
from .specs import ChipSpec

INFEASIBLE_SCORE = -1.0


def design_accuracy(spec: ChipSpec, seed: int = 0, samples: int = 2) -> float:
    """Fraction of output error kept by the accumulator vs exact int32."""
    n = min(spec.array_n, 16)
    rng = random.Random(seed + 777)
    total = 0.0
    count = 0
    for _ in range(samples):
        a = random_matrix(n, rng)
        b = random_matrix(n, rng)
        exact = exact_matmul(a, b)
        got = golden_matmul(a, b, spec.acc_width)
        for e, g in zip(exact, got):
            denom = max(abs(e), 1)
            total += 1.0 - min(1.0, abs(e - g) / denom)
            count += 1
    return total / count if count else 0.0


@dataclass(frozen=True)
class Evaluation:
    spec: ChipSpec
    verify: VerificationReport
    accuracy: float
    ppa: PPAMetrics
    feasible: bool
    score: float
    reasons: list[str] = field(default_factory=list)

    @property
    def verify_passed(self) -> bool:
        return self.verify.passed

    def to_dict(self) -> dict:
        return {
            "score": round(self.score, 2),
            "feasible": self.feasible,
            "accuracy": round(self.accuracy, 5),
            "verify_passed": self.verify_passed,
            "ppa": self.ppa.to_dict(),
            "reasons": list(self.reasons),
        }


def evaluate(spec: ChipSpec, seed: int = 0) -> Evaluation:
    errors = spec.validate()
    if errors:
        ppa = estimate_ppa(spec) if spec.array_n > 0 else _dummy_ppa()
        return Evaluation(
            spec=spec,
            verify=VerificationReport([]),
            accuracy=0.0,
            ppa=ppa,
            feasible=False,
            score=INFEASIBLE_SCORE,
            reasons=[f"invalid spec: {'; '.join(errors)}"],
        )

    verify = verify_design(spec, seed=seed)
    accuracy = design_accuracy(spec, seed=seed)
    ppa = estimate_ppa(spec)

    reasons: list[str] = []
    if not verify.passed:
        reasons.append("verification failed: " + verify.summary())
    if accuracy < spec.min_accuracy:
        reasons.append(f"accuracy {accuracy:.3f} < gate {spec.min_accuracy:.2f}")
    if not ppa.timing_ok:
        reasons.append(
            f"timing: freq {spec.freq_mhz} MHz > max {ppa.max_feasible_freq_mhz:.0f} MHz"
        )
    if not ppa.area_ok:
        reasons.append(f"area {ppa.area_mm2:.3f} mm2 > budget {spec.max_area_mm2}")
    if not ppa.power_ok:
        reasons.append(f"power {ppa.power_mw:.1f} mW > budget {spec.max_power_mw}")

    feasible = not reasons
    score = ppa.gops_per_watt * accuracy if feasible else INFEASIBLE_SCORE
    return Evaluation(
        spec=spec,
        verify=verify,
        accuracy=accuracy,
        ppa=ppa,
        feasible=feasible,
        score=score,
        reasons=reasons,
    )


def _dummy_ppa() -> PPAMetrics:
    return PPAMetrics(
        area_mm2=0.0,
        power_mw=0.0,
        peak_gops=0.0,
        effective_gops=0.0,
        utilization=0.0,
        gops_per_watt=0.0,
        max_feasible_freq_mhz=0.0,
        timing_ok=False,
        area_ok=False,
        power_ok=False,
    )
