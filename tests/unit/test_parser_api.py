import pytest
from thm2org.parser import parse_api


@pytest.mark.unit
def test_parse_api_returns_expected_structure():
    raw = {
        "status": "success",
        "data": []
    }

    result = parse_api(raw)

    assert "tasks" in result
    assert isinstance(result["tasks"], list)


@pytest.mark.unit
def test_parse_api_parses_tasks():
    raw = {
        "data": [
            {"title": "Task 1"}
        ]
    }

    result = parse_api(raw)

    assert result["tasks"][0]["title"] == "Task 1"


@pytest.mark.unit
def test_parse_api_parses_description():
    raw = {
        "data": [
            {"title": "Task 1", "description": "Hello world"}
        ]
    }

    result = parse_api(raw)

    assert result["tasks"][0]["description"] == "Hello world"


@pytest.mark.unit
def test_parse_api_parses_questions():
    raw = {
        "data": [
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


@pytest.mark.unit
def test_parse_api_parses_answers_from_progress():
    raw = {
        "data": [
            {
                "title": "Task 1",
                "questions": [
                    {
                        "question": "What is X?",
                        "progress": {
                            "submission": "AnswerX"
                        }
                    }
                ]
            }
        ]
    }

    result = parse_api(raw)

    q = result["tasks"][0]["questions"][0]

    assert q["answer"] == "AnswerX"


@pytest.mark.unit
def test_parse_api_parses_hints():
    raw = {
        "data": [
            {
                "title": "Task 1",
                "questions": [
                    {"question": "Q1", "hint": "hint1"}
                ]
            }
        ]
    }

    result = parse_api(raw)

    q = result["tasks"][0]["questions"][0]

    assert q["hint"] == "hint1"


@pytest.mark.unit
def test_parse_api_handles_empty_input():
    result = parse_api({})

    assert result["tasks"] == []


@pytest.mark.unit
def test_parse_api_handles_missing_fields():
    raw = {"data": [{}]}

    result = parse_api(raw)

    task = result["tasks"][0]

    assert task["title"] == ""
    assert task["description"] == ""
    assert task["questions"] == []
