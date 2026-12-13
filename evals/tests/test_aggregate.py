import pytest

from evals.scoring.aggregate import (
    VariantScore,
    aggregate,
    pareto_frontier,
    select_winner,
)


def _scores():
    return [
        VariantScore("baseline", density=1.00, retention=1.00, readability=4.30, n_items=10),
        VariantScore("naive-concise", density=0.30, retention=0.60, readability=4.20, n_items=10),
        VariantScore("hybrid", density=0.55, retention=0.98, readability=4.10, n_items=10),
        VariantScore("telegraphic", density=0.40, retention=0.97, readability=3.20, n_items=10),
    ]


def test_aggregate_means_per_variant():
    rows = [
        {"item_id": "i1", "variant_id": "a", "density": 0.5, "retention": 1.0, "readability": 4.0},
        {"item_id": "i1", "variant_id": "a", "density": 0.7, "retention": 0.8, "readability": 3.0},
    ]

    scores = aggregate(rows)

    assert len(scores) == 1
    assert scores[0].density == pytest.approx(0.6)
    assert scores[0].retention == pytest.approx(0.9)
    assert scores[0].readability == pytest.approx(3.5)


def test_aggregate_counts_distinct_items_not_rows():
    rows = [
        {"item_id": "i1", "variant_id": "a", "density": 0.5, "retention": 1.0, "readability": 4.0},
        {"item_id": "i1", "variant_id": "a", "density": 0.7, "retention": 0.8, "readability": 3.0},
        {"item_id": "i2", "variant_id": "a", "density": 0.6, "retention": 0.9, "readability": 3.5},
    ]

    assert aggregate(rows)[0].n_items == 2


def test_winner_requires_retention_floor():
    # naive-concise is densest but loses 40% of the baseline's claims.
    assert select_winner(_scores()).variant_id == "hybrid"


def test_winner_requires_readability_margin():
    # telegraphic retains 97% but is 1.1 below baseline readability.
    winner = select_winner(_scores())
    assert winner.variant_id != "telegraphic"


def test_no_winner_when_all_variants_fail():
    scores = [
        VariantScore("baseline", 1.0, 1.0, 4.3, 10),
        VariantScore("bad", 0.2, 0.4, 2.0, 10),
    ]

    assert select_winner(scores) is None


def test_pareto_frontier_excludes_dominated():
    scores = _scores() + [
        # Worse than hybrid on every axis: denser, less retained, less readable.
        VariantScore("dominated", density=0.80, retention=0.90, readability=3.90, n_items=10),
    ]

    frontier = {s.variant_id for s in pareto_frontier(scores)}

    assert "dominated" not in frontier
    # naive-concise is the density extreme, so it stays on the frontier even
    # though it fails the retention gate.
    assert "naive-concise" in frontier
    assert "baseline" in frontier
