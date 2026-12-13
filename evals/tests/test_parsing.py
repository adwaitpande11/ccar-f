import pytest

from evals.scoring.parsing import extract_json


def test_plain_json():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_fenced_json():
    assert extract_json('Here you go:\n```json\n{"a": 1}\n```\nDone.') == {"a": 1}


def test_json_embedded_in_prose():
    assert extract_json('Sure. {"score": 4} Hope that helps.') == {"score": 4}


def test_array_payload():
    assert extract_json("[true, false]") == [True, False]


def test_no_json_raises():
    with pytest.raises(ValueError):
        extract_json("no json here at all")
