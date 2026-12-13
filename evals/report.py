"""Render results/raw.jsonl into a Markdown summary.

Kept separate from the runner so the table can be regenerated without spending
a single API call.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evals.config import load_variants
from evals.scoring.aggregate import (
    READABILITY_MARGIN,
    RETENTION_FLOOR,
    aggregate,
    pareto_frontier,
    select_winner,
)

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "results" / "raw.jsonl"
SUMMARY_PATH = ROOT / "results" / "summary.md"


def load_rows(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _scored(rows: list[dict]) -> list[dict]:
    return [
        row
        for row in rows
        if row.get("retention") is not None and row.get("readability") is not None
    ]


def render(rows: list[dict]) -> str:
    variants = {v.id: v.label for v in load_variants()}
    scored = _scored(rows)
    excluded = len(rows) - len(scored)

    scores = aggregate(scored)
    winner = select_winner(scores)
    frontier = pareto_frontier(scores)
    baseline = next((s for s in scores if s.variant_id == "baseline"), None)

    lines: list[str] = []
    lines.append("# Results")
    lines.append("")
    lines.append(
        f"Winner rule: retention >= {RETENTION_FLOOR:.0%} of baseline, "
        f"readability >= baseline - {READABILITY_MARGIN}, then lowest density."
    )
    lines.append("")
    lines.append("| Variant | Density | Retention | Readability | Items |")
    lines.append("|---|---|---|---|---|")
    for score in scores:
        marker = " **<- winner**" if winner and score.variant_id == winner.variant_id else ""
        lines.append(
            f"| {variants.get(score.variant_id, score.variant_id)}{marker} "
            f"| {score.density:.2f} "
            f"| {score.retention:.0%} "
            f"| {score.readability:.2f} "
            f"| {score.n_items} |"
        )
    lines.append("")

    if winner:
        lines.append(
            f"**Winner:** `{winner.variant_id}` -- {winner.density:.2f}x baseline tokens, "
            f"{winner.retention:.0%} retention, {winner.readability:.2f}/5 readability."
        )
    else:
        lines.append(
            "**No variant passed both gates.** Every compressed variant lost too much "
            "information or readability. That is a result, not a failure."
        )
    lines.append("")

    lines.append("## Pareto frontier")
    lines.append("")
    lines.append("Variants not dominated on all three axes:")
    lines.append("")
    for score in frontier:
        lines.append(
            f"- `{score.variant_id}` -- density {score.density:.2f}, "
            f"retention {score.retention:.0%}, readability {score.readability:.2f}"
        )
    lines.append("")

    if baseline:
        lines.append("## Baseline reference")
        lines.append("")
        lines.append(
            f"Baseline density is 1.00 by construction. Baseline retention "
            f"{baseline.retention:.0%}, readability {baseline.readability:.2f}."
        )
        lines.append("")

    if excluded:
        lines.append(
            f"_{excluded} response(s) excluded from scoring (truncated at max_tokens)._"
        )
        lines.append("")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render results summary")
    parser.add_argument("--raw", type=Path, default=RAW_PATH)
    parser.add_argument("--out", type=Path, default=SUMMARY_PATH)
    args = parser.parse_args(argv)

    rows = load_rows(args.raw)
    args.out.write_text(render(rows))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
