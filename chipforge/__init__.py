"""chipforge: an AI pipeline that helps design an LLM chip.

It designs and optimizes `mat8`, a small INT8 matrix-multiply accelerator.
The pipeline uses four open-source workflows:

- superpowers agent skills (``skills/``)
- a crewAI-style agent crew (``chipforge.crew``)
- a Karpathy-autoresearch-style bounded experiment loop (``chipforge.autoresearch``)
- claude-cookbooks-style tool use and evals (``chipforge.cookbook`` and ``notebooks/``)
"""

__version__ = "0.1.0"
