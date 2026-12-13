"""Aggregation and winner selection.

Winner rule (pre-registered, decided before any results were seen):

  1. retention >= 95% of the baseline's retention
  2. readability >= baseline readability - 0.3
  3. among survivors, lowest density wins

Density is output tokens relative to the baseline for the same item, so 0.5
means "half the words". The baseline scores 1.0 by construction.

The Pareto frontier is reported separately: a variant is on it if no other
variant beats it on all three axes.
"""

from __future__ import annotations

from dataclasses import dataclass

RETENTION_FLOOR = 0.95
READABILITY_MARGIN = 0.3


@dataclass(frozen=True)
class VariantScore:
    variant_id: str
    density: float
    retention: float
    readability: float
    n_items: int


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def aggregate(rows: list[dict]) -> list[VariantScore]:
    """Collapse per-item rows into one score per variant.

    `rows` entries need: variant_id, density, retention, readability.
    """
    by_variant: dict[str, list[dict]] = {}
    for row in rows:
        by_variant.setdefault(row["variant_id"], []).append(row)

    scores = [
        VariantScore(
            variant_id=variant_id,
            density=_mean([r["density"] for r in group]),
            retention=_mean([r["retention"] for r in group]),
            readability=_mean([r["readability"] for r in group]),
            n_items=len({r["item_id"] for r in group}),
        )
        for variant_id, group in by_variant.items()
    ]
    return sorted(scores, key=lambda s: s.density)


def select_winner(scores: list[VariantScore]) -> VariantScore | None:
    baseline = next((s for s in scores if s.variant_id == "baseline"), None)
    if baseline is None:
        raise ValueError("No baseline variant in scores")

    survivors = [
        s
        for s in scores
        if s.variant_id != "baseline"
        and s.retention >= baseline.retention * RETENTION_FLOOR
        and s.readability >= baseline.readability - READABILITY_MARGIN
    ]
    if not survivors:
        return None
    return min(survivors, key=lambda s: s.density)


def pareto_frontier(scores: list[VariantScore]) -> list[VariantScore]:
    """Variants not dominated on all three axes (lower density is better)."""
    frontier = []
    for candidate in scores:
        dominated = any(
            other.variant_id != candidate.variant_id
            and other.density <= candidate.density
            and other.retention >= candidate.retention
            and other.readability >= candidate.readability
            and (
                other.density < candidate.density
                or other.retention > candidate.retention
                or other.readability > candidate.readability
            )
            for other in scores
        )
        if not dominated:
            frontier.append(candidate)
    return sorted(frontier, key=lambda s: s.density)
