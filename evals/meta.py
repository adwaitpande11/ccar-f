"""Generate the viewer metadata sidecar.

The results file records only ids. Prompts and human-readable variant labels
live in the eval definition (YAML), which a browser cannot read without a YAML
parser. This command flattens both into one small JSON contract the viewer can
fetch.

The sidecar describes the eval definition, not a run, so it stays valid across
models and runs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evals.config import load_items, load_variants

ROOT = Path(__file__).resolve().parent.parent
META_PATH = ROOT / "results" / "meta.json"


def build_meta() -> dict:
    items = load_items()
    variants = load_variants()
    return {
        "items": {
            item.id: {"prompt": item.prompt, "category": item.category}
            for item in items
        },
        "variants": {
            variant.id: {"label": variant.label, "system": variant.system}
            for variant in variants
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate results/meta.json")
    parser.add_argument("--out", type=Path, default=META_PATH)
    args = parser.parse_args(argv)

    meta = build_meta()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")

    print(
        f"wrote {args.out} "
        f"({len(meta['items'])} items, {len(meta['variants'])} variants)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
