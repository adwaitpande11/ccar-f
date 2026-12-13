"""Reference-based retention.

The baseline answer *is* the reference. We extract its atomic claims once, then
ask a judge which of those claims survive in each candidate response. This
needs no human-authored ground truth and measures exactly the thing under test:
did compression lose information the default answer contained?

Known limitation: it measures preservation of the baseline, not universal
correctness. A wrong baseline yields a wrong reference.
"""

from __future__ import annotations

from dataclasses import dataclass

from evals.providers.base import Provider
from evals.scoring.parsing import extract_json

MAX_CLAIMS = 60
CLAIMS_PER_JUDGE_CALL = 15

EXTRACT_SYSTEM = """\
You extract atomic claims from an answer.

A claim is a single assertion: one fact, one step, one recommendation, or one
caveat. Split compound sentences. Do not merge related points. Do not add
claims the answer does not make. Do not judge correctness.

Return JSON only, in this exact shape:
{"claims": ["...", "..."]}

Each claim must be a standalone sentence understandable without the others.
"""

COVERAGE_SYSTEM = """\
You check which claims a response contains.

For each numbered claim, decide whether the response asserts it. Paraphrase
counts. A claim is covered only if the response actually states it -- not if it
merely implies it vaguely, and not if it is a different claim that happens to
share words.

Return JSON only, in this exact shape:
{"covered": [true, false, ...]}

The array must have exactly one boolean per claim, in order.
"""


@dataclass(frozen=True)
class ClaimSet:
    item_id: str
    claims: list[str]


def extract_claims(
    provider: Provider,
    *,
    model: str,
    item_id: str,
    baseline_answers: list[str],
    max_tokens: int = 2048,
) -> ClaimSet:
    """Union the claims across baseline runs, deduped, capped at MAX_CLAIMS."""
    joined = "\n\n---\n\n".join(
        f"Answer {i + 1}:\n{answer}" for i, answer in enumerate(baseline_answers)
    )
    user = (
        "Extract the atomic claims from these answers to the same question. "
        "Merge duplicates across answers into one claim.\n\n" + joined
    )
    completion = provider.complete(
        model=model, system=EXTRACT_SYSTEM, user=user, max_tokens=max_tokens
    )
    data = extract_json(completion.text)
    claims = [str(c).strip() for c in data.get("claims", []) if str(c).strip()]

    deduped: list[str] = []
    seen: set[str] = set()
    for claim in claims:
        key = " ".join(claim.lower().split())
        if key not in seen:
            seen.add(key)
            deduped.append(claim)

    return ClaimSet(item_id=item_id, claims=deduped[:MAX_CLAIMS])


def score_coverage(
    provider: Provider,
    *,
    model: str,
    claims: list[str],
    answer: str,
    max_tokens: int = 512,
    attempts: int = 3,
) -> float:
    """Fraction of claims present in `answer`. Returns 0.0 for an empty set.

    Claims are judged in batches so a long claim set is never truncated by
    position -- truncation would silently drop whole topics from the reference.

    Judges occasionally return the wrong number of verdicts. We retry, then
    fall back to treating missing verdicts as uncovered -- conservative, since
    it can only lower a variant's retention, never inflate it.
    """
    if not claims:
        return 0.0

    covered_total = 0
    for start in range(0, len(claims), CLAIMS_PER_JUDGE_CALL):
        batch = claims[start : start + CLAIMS_PER_JUDGE_CALL]
        covered_total += _score_batch(
            provider,
            model=model,
            claims=batch,
            answer=answer,
            max_tokens=max_tokens,
            attempts=attempts,
        )

    return covered_total / len(claims)


def _score_batch(
    provider: Provider,
    *,
    model: str,
    claims: list[str],
    answer: str,
    max_tokens: int,
    attempts: int,
) -> int:
    numbered = "\n".join(f"{i + 1}. {claim}" for i, claim in enumerate(claims))
    user = f"Claims:\n{numbered}\n\nResponse:\n{answer}"

    covered: list = []
    for _ in range(attempts):
        completion = provider.complete(
            model=model, system=COVERAGE_SYSTEM, user=user, max_tokens=max_tokens
        )
        data = extract_json(completion.text)
        covered = data.get("covered", [])
        if len(covered) == len(claims):
            return sum(1 for flag in covered if flag)

    # Fall back: align what we got, treat the rest as uncovered.
    aligned = list(covered[: len(claims)]) + [False] * (len(claims) - len(covered))
    return sum(1 for flag in aligned if flag)
