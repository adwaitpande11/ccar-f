import pytest

from evals.scoring.coverage import extract_claims, score_coverage


def test_extract_claims_dedupes_and_caps(fake_provider_factory):
    claims = [f"claim {i}" for i in range(80)]
    provider = fake_provider_factory([f'{{"claims": {claims!r}}}'.replace("'", '"')])

    result = extract_claims(
        provider, model="m", item_id="i1", baseline_answers=["a", "b"]
    )

    assert len(result.claims) == 60
    assert result.claims[0] == "claim 0"


def test_coverage_batches_long_claim_sets(fake_provider_factory):
    # 20 claims -> two judge calls of 15 and 5, never truncated.
    provider = fake_provider_factory(
        ['{"covered": [true, true, true, true, true, true, true, true, true, true, true, true, true, true, true]}',
         '{"covered": [true, false, false, false, false]}']
    )

    score = score_coverage(
        provider, model="m", claims=[f"c{i}" for i in range(20)], answer="x"
    )

    assert score == pytest.approx(16 / 20)
    assert len(provider.calls) == 2


def test_extract_claims_merges_duplicates(fake_provider_factory):
    provider = fake_provider_factory(
        ['{"claims": ["Uses ANN search", "uses ann search", "Stores embeddings"]}']
    )

    result = extract_claims(
        provider, model="m", item_id="i1", baseline_answers=["a"]
    )

    assert result.claims == ["Uses ANN search", "Stores embeddings"]


def test_coverage_is_fraction_covered(fake_provider_factory):
    provider = fake_provider_factory(['{"covered": [true, false, true, true]}'])

    score = score_coverage(
        provider, model="m", claims=["a", "b", "c", "d"], answer="whatever"
    )

    assert score == pytest.approx(0.75)


def test_coverage_empty_claim_set_is_zero(fake_provider_factory):
    provider = fake_provider_factory([])

    assert score_coverage(provider, model="m", claims=[], answer="x") == 0.0


def test_coverage_retries_then_falls_back_conservatively(fake_provider_factory):
    # Three malformed responses, then the fallback: 1 of 2 covered.
    provider = fake_provider_factory(
        ['{"covered": [true]}', '{"covered": [true]}', '{"covered": [true]}']
    )

    score = score_coverage(provider, model="m", claims=["a", "b"], answer="x")

    assert score == pytest.approx(0.5)
    assert len(provider.calls) == 3


def test_coverage_retry_recovers_on_second_attempt(fake_provider_factory):
    provider = fake_provider_factory(
        ['{"covered": [true]}', '{"covered": [true, false]}']
    )

    score = score_coverage(provider, model="m", claims=["a", "b"], answer="x")

    assert score == pytest.approx(0.5)
    assert len(provider.calls) == 2
