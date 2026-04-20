from thm2org.parser import parse_api


def test_parse_api_returns_expected_structure():
    raw = {
        "name": "Test Room",
        "tasks": []
    }

    result = parse_api(raw)

    assert result["room_name"] == "Test Room"
    assert "tasks" in result
    assert isinstance(result["tasks"], list)


def test_parse_api_parses_tasks():
    raw = {
        "name": "Test Room",
        "tasks": [
            {"title": "Task 1"}
        ]
    }

    result = parse_api(raw)

    assert result["tasks"][0]["title"] == "Task 1"


def test_parse_api_parses_description():
    raw = {
        "name": "Test",
        "tasks": [
            {"title": "Task 1", "description": "Hello world"}
        ]
    }

    result = parse_api(raw)

    assert result["tasks"][0]["description"] == "Hello world"


def test_parse_api_parses_questions():
    raw = {
        "name": "Test",
        "tasks": [
            {
                "title": "Task 1",
                "questions": [
                    {"question": "What is X?"}
                ]
            }
        ]
    }

    result = parse_api(raw)

    q = result["tasks"][0]["questions"][0]

    assert q["question"] == "What is X?"
    assert q["answer"] is None


def test_parse_api_parses_hints():
    raw = {
        "name": "Test",
        "tasks": [
            {
                "title": "Task 1",
                "hints": ["hint1", "hint2"]
            }
        ]
    }

    result = parse_api(raw)

    assert result["tasks"][0]["hints"] == ["hint1", "hint2"]


def test_parse_api_handles_empty_input():
    result = parse_api({})

    assert result["room_name"] == ""
    assert result["tasks"] == []


def test_parse_api_handles_missing_fields():
    raw = {"tasks": [{}]}

    result = parse_api(raw)

    task = result["tasks"][0]

    assert task["title"] == ""
    assert task["description"] == ""
    assert task["questions"] == []
