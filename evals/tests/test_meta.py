import json

from evals.config import load_items, load_variants
from evals.meta import build_meta


def test_meta_covers_every_item_and_variant():
    meta = build_meta()

    assert set(meta["items"]) == {item.id for item in load_items()}
    assert set(meta["variants"]) == {variant.id for variant in load_variants()}


def test_meta_item_shape():
    meta = build_meta()

    for entry in meta["items"].values():
        assert set(entry) == {"prompt", "category"}
        assert entry["prompt"].strip()
        assert entry["category"].strip()


def test_meta_variant_shape():
    meta = build_meta()

    for entry in meta["variants"].values():
        assert set(entry) == {"label", "system"}
        assert entry["label"].strip()
        assert isinstance(entry["system"], str)


def test_meta_system_matches_yaml():
    meta = build_meta()

    for variant in load_variants():
        assert meta["variants"][variant.id]["system"] == variant.system


def test_meta_baseline_system_is_empty():
    meta = build_meta()

    assert meta["variants"]["baseline"]["system"] == ""


def test_meta_prompts_match_yaml():
    meta = build_meta()

    for item in load_items():
        assert meta["items"][item.id]["prompt"] == item.prompt
        assert meta["items"][item.id]["category"] == item.category


def test_meta_is_json_serializable():
    assert json.loads(json.dumps(build_meta())) == build_meta()
