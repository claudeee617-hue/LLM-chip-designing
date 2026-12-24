"""Bounded autonomous research loop, in the spirit of karpathy/autoresearch.

The contract lives in ``program.md`` at the repo root. Each iteration
proposes one candidate design, evaluates it with the fixed metric, keeps
it only when it beats the best feasible design, and logs the result.
"""

from .ledger import append_record, read_ledger
from .loop import HeuristicMutator, IterationRecord, ResearchResult, run_autoresearch

__all__ = [
    "HeuristicMutator",
    "IterationRecord",
    "ResearchResult",
    "append_record",
    "read_ledger",
    "run_autoresearch",
]
