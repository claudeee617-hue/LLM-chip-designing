"""Design artifacts: golden model, RTL generator, verifier, and PPA proxy."""

from .model import (
    exact_matmul,
    golden_matmul,
    random_matrix,
    reference_matmul,
    wrap_to_signed,
)
from .ppa import PPAMetrics, estimate_ppa, max_feasible_freq
from .rtl import generate_sv, generate_testbench
from .verify import CheckResult, VerificationReport, verify_design

__all__ = [
    "CheckResult",
    "PPAMetrics",
    "VerificationReport",
    "estimate_ppa",
    "exact_matmul",
    "generate_sv",
    "generate_testbench",
    "golden_matmul",
    "max_feasible_freq",
    "random_matrix",
    "reference_matmul",
    "verify_design",
    "wrap_to_signed",
]
