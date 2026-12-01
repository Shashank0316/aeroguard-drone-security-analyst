import pytest

from aeroguard.vision.vlm import _extract_json


def test_vlm_json_parser_accepts_fenced_json():
    value = _extract_json('```json\n{"frame_description":"A car is parked.","detections":[]}\n```')
    assert value["frame_description"] == "A car is parked."
    assert value["detections"] == []


def test_vlm_json_parser_rejects_non_json_output():
    with pytest.raises(ValueError, match="did not contain a JSON object"):
        _extract_json("I cannot inspect this frame.")
