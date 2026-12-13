"""Blinded readability judging.

The judge sees only the original question and the response. It never sees the
variant id, the system prompt, or any other response, so it cannot anchor on
style labels or compare candidates against each other.

Self-preference caveat: when the judge and the subject are the same model,
absolute scores inflate. Because every candidate is produced by the same model,
the inflation is roughly uniform, so *relative* comparisons stay meaningful.
The winner rule therefore gates on readability relative to baseline, not on an
absolute threshold.
"""

from __future__ import annotations

import re

from evals.providers.base import Provider
from evals.scoring.parsing import extract_json

JUDGE_SYSTEM = """\
You rate how easy an answer is to read and act on.

Score 1-5:
5 = effortless. Clear structure, no filler, nothing to re-read.
4 = easy. Minor friction only.
3 = workable. Some density or padding slows the reader.
2 = hard. Requires re-reading to extract the point.
1 = very hard. Telegraphic, ambiguous, or buried in filler.

Judge readability only. Do not reward length, and do not penalise brevity.
A short answer that is clear scores high. A dense answer that must be decoded
scores low even if it is factually complete.

Return JSON only, in this exact shape:
{"score": 4, "reason": "one short sentence"}
"""


def score_readability(
    provider: Provider,
    *,
    model: str,
    question: str,
    answer: str,
    max_tokens: int = 256,
    attempts: int = 3,
) -> tuple[float, str]:
    """Return (score 1-5, reason).

    Judges occasionally answer in prose instead of JSON. We retry, then fall
    back to reading a leading integer, which is what the prose form always
    starts with.
    """
    user = f"Question:\n{question}\n\nAnswer:\n{answer}"

    for _ in range(attempts):
        completion = provider.complete(
            model=model, system=JUDGE_SYSTEM, user=user, max_tokens=max_tokens
        )
        try:
            data = extract_json(completion.text)
            score = float(data["score"])
            reason = str(data.get("reason", ""))
        except (ValueError, KeyError, TypeError):
            score, reason = _parse_prose_score(completion.text)

        if 1.0 <= score <= 5.0:
            return score, reason

    raise ValueError(f"Judge never returned a usable score: {completion.text[:200]!r}")


def _parse_prose_score(text: str) -> tuple[float, str]:
    """Read a leading 1-5 integer from prose, e.g. '4\\n\\nThe answer is...'."""
    match = re.match(r"\s*([1-5])\b", text)
    if not match:
        return 0.0, ""
    return float(match.group(1)), text[match.end() :].strip()
