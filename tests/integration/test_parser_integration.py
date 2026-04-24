import pytest
from thm2org.parser import parse_api


@pytest.mark.integration
def test_parse_real_fixture(load_fixture):
    raw = load_fixture("room_packetsframes.json")

    result = parse_api(raw)

    assert len(result["tasks"]) > 0


@pytest.mark.integration
def test_parse_api_real_fixture(load_fixture):
    raw = load_fixture("room_packetsframes.json")

    result = parse_api(raw)

    # Structure
    assert "tasks" in result
    assert len(result["tasks"]) == 1

    task = result["tasks"][0]

    # Task fields
    assert task["title"] == "What are Packets and Frames"
    assert "Packets and frames explanation" in task["description"]

    # Questions
    assert len(task["questions"]) == 2

    q1 = task["questions"][0]
    assert q1["question"].startswith("What is the name")
    assert q1["answer"] == "Packet"
    assert q1["hint"] == "Packet/Frame"

    q2 = task["questions"][1]
    assert q2["answer"] == "Frame"
