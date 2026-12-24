"""Verification checks for one design point.

These checks run in fixed time on the golden model and on the generated
RTL text. They are the correctness gate for the autoresearch loop.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from ..specs import ChipSpec
from .model import golden_matmul, random_matrix, reference_matmul
from .rtl import generate_sv


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class VerificationReport:
    checks: list[CheckResult]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def failed(self) -> list[CheckResult]:
        return [c for c in self.checks if not c.passed]

    def summary(self) -> str:
        total = len(self.checks)
        ok = sum(1 for c in self.checks if c.passed)
        head = f"{ok}/{total} checks passed"
        bad = self.failed()
        if bad:
            head += " | failed: " + "; ".join(f"{c.name} ({c.detail})" for c in bad)
        return head

    def to_dict(self) -> dict:
        return {
            "passed": self.passed,
            "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
        }


def _diff(name: str, got: list[int], expected: list[int], n: int) -> CheckResult:
    mismatches = [i for i, (g, e) in enumerate(zip(got, expected)) if g != e]
    if mismatches:
        i = mismatches[0]
        return CheckResult(
            name,
            False,
            f"{len(mismatches)} mismatches, first at {i}: got {got[i]} expected {expected[i]}",
        )
    return CheckResult(name, True, f"{n * n} outputs match")


def verify_design(spec: ChipSpec, seed: int = 0) -> VerificationReport:
    errors = spec.validate()
    if errors:
        return VerificationReport([CheckResult("spec_validate", False, "; ".join(errors))])

    n = min(spec.array_n, 16)  # cap work for large arrays
    rng = random.Random(seed)
    acc = spec.acc_width
    checks: list[CheckResult] = []

    a = random_matrix(n, rng)
    b = random_matrix(n, rng)
    checks.append(_diff("random", golden_matmul(a, b, acc), reference_matmul(a, b, acc), n))

    zeros = [[0] * n for _ in range(n)]
    checks.append(_diff("zeros", golden_matmul(zeros, b, acc), reference_matmul(zeros, b, acc), n))

    identity = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    checks.append(_diff("identity", golden_matmul(a, identity, acc), reference_matmul(a, identity, acc), n))

    extrema = [[-128] * n for _ in range(n)]
    checks.append(_diff("extremes", golden_matmul(extrema, extrema, acc), reference_matmul(extrema, extrema, acc), n))

    big = [[127] * n for _ in range(n)]
    checks.append(_diff("wrap_max", golden_matmul(big, big, acc), reference_matmul(big, big, acc), n))

    rtl = generate_sv(spec)
    needles = [
        "module mat8_accel",
        f"N      = {spec.array_n}",
        f"DATA_W = {spec.data_width}",
        f"ACC_W  = {spec.acc_width}",
        "always_ff",
    ]
    missing = [s for s in needles if s not in rtl]
    checks.append(
        CheckResult("rtl_structure", not missing, "ok" if not missing else f"missing: {missing}")
    )
    return VerificationReport(checks)
