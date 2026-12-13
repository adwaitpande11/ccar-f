import json

from evals.config import load_items, load_variants
from evals.report import render


def _row(variant_id, density, retention, readability):
    return {
        "item_id": "i",
        "variant_id": variant_id,
        "density": density,
        "retention": retention,
        "readability": readability,
    }


def test_render_marks_winner_and_reports_frontier():
    rows = [
        _row("baseline", 1.0, 1.0, 4.3),
        _row("hybrid", 0.55, 0.98, 4.1),
        _row("naive-concise", 0.3, 0.6, 4.2),
    ]

    markdown = render(rows)

    assert "**<- winner**" in markdown
    assert "Hybrid" in markdown
    assert "Pareto frontier" in markdown


def test_render_excludes_truncated_rows():
    rows = [
        _row("baseline", 1.0, 1.0, 4.3),
        {
            "item_id": "i",
            "variant_id": "hybrid",
            "density": 0.1,
            "retention": None,
            "readability": None,
        },
    ]

    markdown = render(rows)

    assert "excluded from scoring" in markdown


def test_render_handles_no_winner():
    rows = [_row("baseline", 1.0, 1.0, 4.3), _row("bad", 0.2, 0.3, 2.0)]

    assert "No variant passed both gates" in render(rows)


def test_fixed_inputs_are_well_formed():
    items = load_items()
    variants = load_variants()

    assert len(items) == 10
    assert len({i.id for i in items}) == 10
    assert len(variants) == 7
    assert next(v for v in variants if v.id == "baseline").system == ""
