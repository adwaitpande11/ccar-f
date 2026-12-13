import pytest

from evals.scoring.coverage import extract_claims, score_coverage


def test_extract_claims_dedupes_and_caps(fake_provider_factory):
    claims = [f"claim {i}" for i in range(20)]
    provider = fake_provider_factory([f'{{"claims": {claims!r}}}'.replace("'", '"')])

    result = extract_claims(
        provider, model="m", item_id="i1", baseline_answers=["a", "b"]
    )

    assert len(result.claims) == 15
    assert result.claims[0] == "claim 0"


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


def test_coverage_rejects_mismatched_verdict_count(fake_provider_factory):
    provider = fake_provider_factory(['{"covered": [true]}'])

    with pytest.raises(ValueError):
        score_coverage(provider, model="m", claims=["a", "b"], answer="x")
