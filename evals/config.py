"""Loading of the fixed eval inputs and pricing table."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
PROMPTS_DIR = ROOT / "prompts"
PRICING_PATH = ROOT / "pricing.yaml"


@dataclass(frozen=True)
class Item:
    id: str
    category: str
    prompt: str


@dataclass(frozen=True)
class Variant:
    id: str
    label: str
    system: str


def load_items(path: Path | None = None) -> list[Item]:
    raw = yaml.safe_load((path or DATA_DIR / "items.yaml").read_text())
    return [Item(**entry) for entry in raw["items"]]


def load_variants(path: Path | None = None) -> list[Variant]:
    raw = yaml.safe_load((path or PROMPTS_DIR / "variants.yaml").read_text())
    variants = [Variant(**entry) for entry in raw["variants"]]
    if not any(v.id == "baseline" for v in variants):
        raise ValueError("variants.yaml must define a 'baseline' variant")
    return variants


def load_pricing(path: Path | None = None) -> dict:
    return yaml.safe_load((path or PRICING_PATH).read_text())
