"""Eval runner.

Phases:
  1. generate   -- every item x variant x run
  2. claims     -- union of baseline answers -> fixed claim set per item
  3. coverage   -- which claims survive in each response
  4. readability-- blinded judge score per response
  5. write      -- results/raw.jsonl

Every call goes through the content-addressed cache, so re-running after a
failure only pays for cells that were never computed.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evals.cache import Cache, CachingProvider, cache_key
from evals.config import Item, Variant, load_items, load_pricing, load_variants
from evals.providers.base import Completion, Provider
from evals.providers.registry import available_providers, get_provider
from evals.scoring.coverage import extract_claims, score_coverage
from evals.scoring.judge import score_readability

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dotenv is in requirements.txt
    load_dotenv = None

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
CACHE_DIR = RESULTS_DIR / "cache"
RAW_PATH = RESULTS_DIR / "raw.jsonl"

MAX_TOKENS = 2048


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prompt-conciseness eval")
    parser.add_argument("--provider", default="anthropic", choices=available_providers())
    parser.add_argument("--model", default="claude-haiku-5-5")
    parser.add_argument("--judge-model", default=None, help="defaults to --model")
    parser.add_argument("--runs", type=int, default=1, help="runs per non-baseline cell")
    parser.add_argument("--baseline-runs", type=int, default=3)
    parser.add_argument("--limit", type=int, default=None, help="use only the first N items")
    parser.add_argument("--max-concurrency", type=int, default=8)
    parser.add_argument("--max-cost", type=float, default=1.0, help="abort above this USD estimate")
    parser.add_argument("--no-cache", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="print call count and cost, then exit")
    return parser.parse_args(argv)


def _estimate(args: argparse.Namespace, n_items: int, n_variants: int) -> tuple[int, float]:
    pricing = load_pricing()
    model_prices = pricing["models"].get(args.model)
    if model_prices is None:
        raise SystemExit(f"No pricing entry for {args.model!r} in evals/pricing.yaml")

    assumed = pricing["assumed_output_tokens"]
    generation_calls = n_items * (args.baseline_runs + (n_variants - 1) * args.runs)
    claim_calls = n_items
    # Claim sets run to ~30-45 claims, judged in batches of 15.
    coverage_calls = generation_calls * 3
    readability_calls = generation_calls
    total_calls = generation_calls + claim_calls + coverage_calls + readability_calls

    output_tokens = (
        generation_calls * assumed["generation"]
        + claim_calls * assumed["claim_extraction"]
        + coverage_calls * assumed["coverage"]
        + readability_calls * assumed["readability"]
    )
    # Rough input estimate: ~150 tokens per call.
    input_tokens = total_calls * 150

    cost = (
        input_tokens / 1_000_000 * model_prices["input_per_mtok"]
        + output_tokens / 1_000_000 * model_prices["output_per_mtok"]
    )
    return total_calls, cost


def _call(
    provider: Provider,
    cache: Cache,
    *,
    model: str,
    system: str | None,
    user: str,
    max_tokens: int,
    purpose: str,
    run: int = 0,
) -> Completion:
    key = cache_key(
        provider=provider.name,
        model=model,
        system=system,
        user=user,
        max_tokens=max_tokens,
        purpose=purpose,
        run=run,
    )
    cached = cache.get(key)
    if cached is not None:
        return cached
    completion = provider.complete(
        model=model, system=system, user=user, max_tokens=max_tokens
    )
    cache.put(key, completion)
    return completion


def _generate_all(
    provider: Provider,
    cache: Cache,
    items: list[Item],
    variants: list[Variant],
    args: argparse.Namespace,
) -> dict[tuple[str, str, int], Completion]:
    jobs = []
    for item in items:
        for variant in variants:
            runs = args.baseline_runs if variant.id == "baseline" else args.runs
            for run in range(runs):
                jobs.append((item, variant, run))

    def work(job):
        item, variant, run = job
        completion = _call(
            provider,
            cache,
            model=args.model,
            system=variant.system or None,
            user=item.prompt,
            max_tokens=MAX_TOKENS,
            purpose="generation",
            run=run,
        )
        return (item.id, variant.id, run), completion

    with ThreadPoolExecutor(max_workers=args.max_concurrency) as pool:
        return dict(pool.map(work, jobs))


def _score_all(
    provider: Provider,
    cache: Cache,
    items: list[Item],
    variants: list[Variant],
    generations: dict[tuple[str, str, int], Completion],
    args: argparse.Namespace,
) -> list[dict]:
    judge_model = args.judge_model or args.model
    rows: list[dict] = []

    for item in items:
        baseline_runs = [
            generations[(item.id, "baseline", run)]
            for run in range(args.baseline_runs)
            if (item.id, "baseline", run) in generations
        ]
        baseline_answers = [c.text for c in baseline_runs if not c.truncated]
        if not baseline_answers:
            print(f"skip {item.id}: no usable baseline answer", file=sys.stderr)
            continue

        claim_set = extract_claims(
            provider,
            model=judge_model,
            item_id=item.id,
            baseline_answers=baseline_answers,
        )
        # Average only over usable runs, so a truncated baseline does not
        # distort every density ratio for this item.
        usable_baselines = [c for c in baseline_runs if not c.truncated]
        baseline_tokens = sum(c.output_tokens for c in usable_baselines) / len(
            usable_baselines
        )

        for variant in variants:
            runs = args.baseline_runs if variant.id == "baseline" else args.runs
            for run in range(runs):
                completion = generations.get((item.id, variant.id, run))
                if completion is None:
                    continue

                row = {
                    "item_id": item.id,
                    "category": item.category,
                    "variant_id": variant.id,
                    "run": run,
                    "provider": provider.name,
                    "model": args.model,
                    "input_tokens": completion.input_tokens,
                    "output_tokens": completion.output_tokens,
                    "density": completion.output_tokens / baseline_tokens,
                    "truncated": completion.truncated,
                    "text": completion.text,
                }

                if completion.truncated:
                    # A truncated answer is incomplete, not concise. Exclude it
                    # from scoring rather than letting it win on density.
                    row.update(retention=None, readability=None, readability_reason="truncated")
                    rows.append(row)
                    continue

                row["retention"] = score_coverage(
                    provider,
                    model=judge_model,
                    claims=claim_set.claims,
                    answer=completion.text,
                )
                readability, reason = score_readability(
                    provider,
                    model=judge_model,
                    question=item.prompt,
                    answer=completion.text,
                )
                row["readability"] = readability
                row["readability_reason"] = reason
                rows.append(row)

    return rows


def main(argv: list[str] | None = None) -> int:
    if load_dotenv is not None:
        load_dotenv()

    args = parse_args(argv)
    items = load_items()
    variants = load_variants()
    if args.limit:
        items = items[: args.limit]

    total_calls, cost = _estimate(args, len(items), len(variants))
    print(f"items={len(items)} variants={len(variants)} model={args.model}")
    print(f"calls={total_calls} estimated_cost=${cost:.2f}")

    if args.dry_run:
        return 0

    if cost > args.max_cost:
        print(
            f"abort: estimated ${cost:.2f} exceeds --max-cost ${args.max_cost:.2f}",
            file=sys.stderr,
        )
        return 2

    try:
        provider = get_provider(args.provider)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    cache = Cache(CACHE_DIR, enabled=not args.no_cache)
    scoring_provider = CachingProvider(provider, cache)

    generations = _generate_all(provider, cache, items, variants, args)
    rows = _score_all(scoring_provider, cache, items, variants, generations, args)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with RAW_PATH.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(rows)} rows to {RAW_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
