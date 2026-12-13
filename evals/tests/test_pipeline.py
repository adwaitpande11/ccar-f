"""End-to-end pipeline test with a scripted provider. No network."""

from __future__ import annotations

import json

from evals.providers.base import Completion
from evals.runner import _generate_all, _score_all, parse_args
from evals.cache import Cache
from evals.config import Item, Variant
from evals.report import render


class ScriptedProvider:
    """Answers by inspecting the system prompt, so the pipeline sees realistic
    shapes: generation, claim extraction, coverage, and readability."""

    name = "scripted"

    def __init__(self) -> None:
        self.calls = 0

    def complete(self, *, model, system, user, max_tokens) -> Completion:
        self.calls += 1
        system = system or ""

        if "extract atomic claims" in system:
            text = json.dumps({"claims": ["claim one", "claim two", "claim three"]})
        elif "check which claims" in system:
            text = json.dumps({"covered": [True, True, False]})
        elif "rate how easy" in system:
            text = json.dumps({"score": 4, "reason": "clear"})
        else:
            # Generation. Baseline is long; compressed variants are short.
            text = "word " * (40 if system == "" else 20)

        return Completion(
            text=text,
            input_tokens=10,
            output_tokens=len(text.split()),
            model=model,
            stop_reason="end_turn",
        )


def _fixtures():
    items = [
        Item(id="i1", category="explanation", prompt="Explain X."),
        Item(id="i2", category="code", prompt="Write Y."),
    ]
    variants = [
        Variant(id="baseline", label="Baseline", system=""),
        Variant(id="hybrid", label="Hybrid", system="Lead with the answer."),
    ]
    return items, variants


def test_pipeline_produces_scored_rows(tmp_path):
    items, variants = _fixtures()
    args = parse_args(["--runs", "1", "--baseline-runs", "2"])
    provider = ScriptedProvider()
    cache = Cache(tmp_path, enabled=True)

    generations = _generate_all(provider, cache, items, variants, args)
    rows = _score_all(provider, cache, items, variants, generations, args)

    assert len(rows) == 2 * (2 + 1)  # 2 items x (2 baseline runs + 1 hybrid run)
    assert all(row["retention"] is not None for row in rows)
    assert all(row["readability"] == 4.0 for row in rows)

    baseline = next(r for r in rows if r["variant_id"] == "baseline")
    hybrid = next(r for r in rows if r["variant_id"] == "hybrid")
    assert baseline["density"] == 1.0
    assert hybrid["density"] < 1.0


def test_pipeline_is_cached_and_resumable(tmp_path):
    items, variants = _fixtures()
    args = parse_args(["--runs", "1", "--baseline-runs", "2"])
    provider = ScriptedProvider()
    cache = Cache(tmp_path, enabled=True)

    _generate_all(provider, cache, items, variants, args)
    first_pass_calls = provider.calls

    # Second pass must hit the cache for every generation call.
    _generate_all(provider, cache, items, variants, args)

    assert provider.calls == first_pass_calls


def test_baseline_runs_are_distinct_calls(tmp_path):
    """Each baseline run must be a separate sample, not a cache hit."""
    items, variants = _fixtures()
    args = parse_args(["--runs", "1", "--baseline-runs", "3"])
    provider = ScriptedProvider()
    cache = Cache(tmp_path, enabled=True)

    generations = _generate_all(provider, cache, items, variants, args)

    baseline_keys = [k for k in generations if k[1] == "baseline"]
    assert len(baseline_keys) == 2 * 3
    assert len({k[2] for k in baseline_keys}) == 3


def test_truncated_responses_are_excluded_from_scoring(tmp_path):
    items, variants = _fixtures()
    args = parse_args(["--runs", "1", "--baseline-runs", "1"])

    class TruncatingProvider(ScriptedProvider):
        def complete(self, *, model, system, user, max_tokens):
            completion = super().complete(
                model=model, system=system, user=user, max_tokens=max_tokens
            )
            if (system or "") == "Lead with the answer.":
                return Completion(
                    text=completion.text,
                    input_tokens=completion.input_tokens,
                    output_tokens=completion.output_tokens,
                    model=completion.model,
                    stop_reason="max_tokens",
                )
            return completion

    provider = TruncatingProvider()
    cache = Cache(tmp_path, enabled=True)

    generations = _generate_all(provider, cache, items, variants, args)
    rows = _score_all(provider, cache, items, variants, generations, args)

    hybrid_rows = [r for r in rows if r["variant_id"] == "hybrid"]
    assert all(r["truncated"] for r in hybrid_rows)
    assert all(r["retention"] is None for r in hybrid_rows)

    markdown = render(rows)
    assert "excluded from scoring" in markdown
