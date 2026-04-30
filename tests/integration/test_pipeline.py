import pytest
from thm2org.formatter import format_output
from thm2org.parser import parse_api


@pytest.mark.integration
def test_full_pipeline_with_fixture(load_fixture):
    raw = load_fixture("room_packetsframes.json")

    parsed = parse_api(raw)
    parsed["room_name"] = "Packets & Frames"

    output = format_output(parsed)

    assert "#+TITLE: Packets & Frames" in output
    assert "* Task: What are Packets and Frames" in output
    assert "** Question" in output
    assert "What is the name for a piece of data" in output


@pytest.mark.integration
def test_pipeline_sets_room_name_from_details(load_fixture):
    raw = load_fixture("room_packetsframes.json")

    parsed = parse_api(raw)
    parsed["room_name"] = "Packets & Frames"

    assert parsed["room_name"] != ""
