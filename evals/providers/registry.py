"""Provider registry.

Adding a backend: implement `Provider` in a new module, then add one entry to
`_FACTORIES`. See docs/adding-a-provider.md.
"""

from __future__ import annotations

from typing import Callable

from evals.providers.base import Provider


def _anthropic() -> Provider:
    from evals.providers.anthropic import AnthropicProvider

    return AnthropicProvider()


_FACTORIES: dict[str, Callable[[], Provider]] = {
    "anthropic": _anthropic,
}


def available_providers() -> list[str]:
    return sorted(_FACTORIES)


def get_provider(name: str) -> Provider:
    try:
        factory = _FACTORIES[name]
    except KeyError:
        raise ValueError(
            f"Unknown provider {name!r}. Available: {', '.join(available_providers())}"
        ) from None
    return factory()
