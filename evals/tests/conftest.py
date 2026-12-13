"""Shared test doubles. No network, no API keys."""

from __future__ import annotations

import pytest

from evals.providers.base import Completion


class FakeProvider:
    """Returns queued responses in order; records the calls it received."""

    name = "fake"

    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)
        self.calls: list[dict] = []

    def complete(self, *, model, system, user, max_tokens) -> Completion:
        self.calls.append(
            {"model": model, "system": system, "user": user, "max_tokens": max_tokens}
        )
        if not self._responses:
            raise AssertionError("FakeProvider ran out of queued responses")
        text = self._responses.pop(0)
        return Completion(
            text=text,
            input_tokens=10,
            output_tokens=len(text.split()),
            model=model,
            stop_reason="end_turn",
        )


@pytest.fixture
def fake_provider_factory():
    def make(responses: list[str]) -> FakeProvider:
        return FakeProvider(responses)

    return make
