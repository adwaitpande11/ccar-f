import pytest

from evals.scoring.judge import score_readability


def test_readability_returns_score_and_reason(fake_provider_factory):
    provider = fake_provider_factory(['{"score": 4, "reason": "clear"}'])

    score, reason = score_readability(
        provider, model="m", question="q", answer="a"
    )

    assert score == 4.0
    assert reason == "clear"


def test_readability_rejects_out_of_range(fake_provider_factory):
    provider = fake_provider_factory(
        ['{"score": 9, "reason": "nope"}'] * 3
    )

    with pytest.raises(ValueError):
        score_readability(provider, model="m", question="q", answer="a")


def test_readability_falls_back_to_prose_score(fake_provider_factory):
    provider = fake_provider_factory(["4\n\nThe answer is clear and well organised."])

    score, reason = score_readability(provider, model="m", question="q", answer="a")

    assert score == 4.0
    assert "well organised" in reason


def test_readability_retries_before_falling_back(fake_provider_factory):
    provider = fake_provider_factory(
        ["no score here", '{"score": 3, "reason": "ok"}']
    )

    score, _ = score_readability(provider, model="m", question="q", answer="a")

    assert score == 3.0
    assert len(provider.calls) == 2


def test_judge_never_sees_variant_identity(fake_provider_factory):
    provider = fake_provider_factory(['{"score": 3, "reason": "ok"}'])

    score_readability(provider, model="m", question="q", answer="a")

    call = provider.calls[0]
    assert "baseline" not in call["user"]
    assert "telegraphic" not in call["user"]
    assert call["user"] == "Question:\nq\n\nAnswer:\na"
