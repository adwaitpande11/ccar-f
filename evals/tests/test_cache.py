import json

from evals.cache import Cache, cache_key
from evals.providers.base import Completion


def _key(**overrides):
    base = dict(
        provider="anthropic",
        model="m",
        system="be concise",
        user="q",
        max_tokens=100,
        purpose="generation",
    )
    base.update(overrides)
    return cache_key(**base)


def test_key_is_stable():
    assert _key() == _key()


def test_key_changes_with_any_input():
    assert _key() != _key(system="be verbose")
    assert _key() != _key(user="other")
    assert _key() != _key(model="m2")
    assert _key() != _key(purpose="coverage")


def test_cache_roundtrip(tmp_path):
    cache = Cache(tmp_path, enabled=True)
    completion = Completion("hello", 1, 2, "m", "end_turn")

    cache.put(_key(), completion)

    assert cache.get(_key()) == completion


def test_cache_miss_returns_none(tmp_path):
    assert Cache(tmp_path, enabled=True).get(_key()) is None


def test_disabled_cache_never_reads_or_writes(tmp_path):
    cache = Cache(tmp_path, enabled=False)
    cache.put(_key(), Completion("x", 1, 1, "m", "end_turn"))

    assert cache.get(_key()) is None
    assert list(tmp_path.iterdir()) == []


def test_cache_file_is_json(tmp_path):
    cache = Cache(tmp_path, enabled=True)
    cache.put(_key(), Completion("hello", 1, 2, "m", "end_turn"))

    payload = json.loads((tmp_path / f"{_key()}.json").read_text())
    assert payload["text"] == "hello"
