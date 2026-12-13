"""Provider seam.

Every model backend implements `Provider.complete`. The eval harness only ever
talks to this interface, so adding OpenAI/Gemini/Ollama/Sarvam later means
writing one adapter and registering it -- no changes to the runner or scoring.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Completion:
    """A single model response plus the accounting needed for scoring."""

    text: str
    input_tokens: int
    output_tokens: int
    model: str
    stop_reason: str | None = None

    @property
    def truncated(self) -> bool:
        """True when the model hit max_tokens and the answer is incomplete."""
        return self.stop_reason == "max_tokens"


@runtime_checkable
class Provider(Protocol):
    """Minimal contract every backend must satisfy."""

    name: str

    def complete(
        self,
        *,
        model: str,
        system: str | None,
        user: str,
        max_tokens: int,
    ) -> Completion:
        """Return one completion for a single-turn request."""
        ...
