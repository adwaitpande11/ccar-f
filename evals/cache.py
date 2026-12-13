"""Content-addressed response cache.

Every model call is keyed by a hash of its full inputs, so a re-run after a
crash costs nothing for cells already computed. This is the mechanism that
makes the harness safe to re-run without re-spending money.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from evals.providers.base import Completion


def cache_key(
    *,
    provider: str,
    model: str,
    system: str | None,
    user: str,
    max_tokens: int,
    purpose: str,
    run: int = 0,
) -> str:
    payload = json.dumps(
        {
            "provider": provider,
            "model": model,
            "system": system or "",
            "user": user,
            "max_tokens": max_tokens,
            "purpose": purpose,
            "run": run,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class Cache:
    def __init__(self, directory: Path, enabled: bool = True) -> None:
        self.directory = directory
        self.enabled = enabled
        if enabled:
            directory.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.directory / f"{key}.json"

    def get(self, key: str) -> Completion | None:
        if not self.enabled:
            return None
        path = self._path(key)
        if not path.exists():
            return None
        data = json.loads(path.read_text())
        return Completion(**data)

    def put(self, key: str, completion: Completion) -> None:
        if not self.enabled:
            return
        # Write-then-rename so a concurrent reader never sees a partial file.
        path = self._path(key)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(completion.__dict__, ensure_ascii=False, indent=2))
        tmp.replace(path)


class CachingProvider:
    """Wraps a provider so scoring calls are cached too.

    Keys on the full request, so distinct purposes (claim extraction, coverage,
    readability) never collide -- each uses a different system prompt.
    """

    def __init__(self, inner, cache: Cache) -> None:
        self._inner = inner
        self._cache = cache
        self.name = inner.name

    def complete(self, *, model, system, user, max_tokens) -> Completion:
        key = cache_key(
            provider=self._inner.name,
            model=model,
            system=system,
            user=user,
            max_tokens=max_tokens,
            purpose="scoring",
        )
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        completion = self._inner.complete(
            model=model, system=system, user=user, max_tokens=max_tokens
        )
        self._cache.put(key, completion)
        return completion
