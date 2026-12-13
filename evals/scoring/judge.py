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
) -> tuple[float, str]:
    """Return (score 1-5, reason). Raises ValueError on malformed judge output."""
    user = f"Question:\n{question}\n\nAnswer:\n{answer}"
    completion = provider.complete(
        model=model, system=JUDGE_SYSTEM, user=user, max_tokens=max_tokens
    )
    data = extract_json(completion.text)
    score = float(data["score"])
    if not 1.0 <= score <= 5.0:
        raise ValueError(f"Judge returned out-of-range score: {score}")
    return score, str(data.get("reason", ""))
