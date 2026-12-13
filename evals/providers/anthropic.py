"""Anthropic adapter.

Only this file knows about the Anthropic SDK. Everything else in the harness
depends on `evals.providers.base.Provider`.
"""

from __future__ import annotations

import os

from anthropic import Anthropic

from evals.providers.base import Completion


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, api_key: str | None = None) -> None:
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Add it to .env or export it."
            )
        self._client = Anthropic(api_key=key)

    def complete(
        self,
        *,
        model: str,
        system: str | None,
        user: str,
        max_tokens: int,
    ) -> Completion:
        params: dict = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": user}],
            # Thinking is adaptive: it triggers on some prompts and not others,
            # and its tokens are invisible to the reader. Left on, it makes
            # density non-comparable across variants and can consume the whole
            # budget, yielding an empty text block. The eval measures visible
            # output, so thinking is off for every call.
            "thinking": {"type": "disabled"},
        }
        # An empty system prompt is the baseline: send nothing at all so the
        # model's true default behaviour is measured.
        if system:
            params["system"] = system

        message = self._client.messages.create(**params)
        text = "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        )
        if not text.strip() and message.stop_reason != "max_tokens":
            raise RuntimeError(
                f"Model returned no text (stop_reason={message.stop_reason!r}, "
                f"blocks={[getattr(b, 'type', '?') for b in message.content]})"
            )
        return Completion(
            text=text,
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
            model=message.model,
            stop_reason=message.stop_reason,
        )
