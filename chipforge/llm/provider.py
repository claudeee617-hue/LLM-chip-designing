"""Free offline provider.

chipforge does not call any paid API. There is no key, no network, and no
model backend. ``LLMClient`` stays as a small interface so the crew and the
tool agent always report ``available == False`` and use the deterministic
free path.
"""

from __future__ import annotations


class LLMClient:
    def __init__(self, mode: str = "offline", model: str = "offline"):
        self.mode = mode
        self.model = model
        self.backend = "offline"

    @classmethod
    def from_env(cls) -> "LLMClient":
        return cls()

    @property
    def available(self) -> bool:
        return False

    def complete(self, system: str, user: str, cache_system: bool = True) -> str:
        """Return offline text. chipforge has no paid model backend."""
        return self._offline(system, user)

    @staticmethod
    def _offline(system: str, user: str) -> str:
        return "[offline] chipforge used its deterministic free path for this step."
