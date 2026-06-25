import pytest
from thm2org.parser import parse_api, strip_html
from unittest.mock import patch


@pytest.mark.unit
def test_parse_api_returns_expected_structure():
    raw = {
        "status": "success",
        "tasks": {
            "data": []
        }
    }

    result = parse_api(raw)

    assert "tasks" in result
    assert isinstance(result["tasks"], list)


@pytest.mark.unit
def test_parse_api_parses_tasks():
    raw = {
        "tasks": {
            "data": [
                {"title": "Task 1"}
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["title"] == "Task 1"


@pytest.mark.unit
def test_parse_api_parses_description():
    raw = {
        "tasks": {
            "data": [
                {"title": "Task 1", "description": "Hello world"}
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["description"] == "Hello world"


@pytest.mark.unit
def test_parse_api_parses_questions():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task 1",
                    "questions": [
                        {"question": "What is X?"}
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    q = result["tasks"][0]["questions"][0]

    assert q["question"] == "What is X?"
    assert q["answer"] is None


@pytest.mark.unit
def test_parse_api_parses_answers_from_progress():
    raw = {
        "tasks": {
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
    }

    result = parse_api(raw)

    q = result["tasks"][0]["questions"][0]

    assert q["answer"] == "AnswerX"


@pytest.mark.unit
def test_parse_api_parses_hints():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task 1",
                    "questions": [
                        {"question": "Q1", "hint": "hint1"}
                    ]
                }
            ]
        }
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
    raw = {"tasks": {"data": [{}]}}

    result = parse_api(raw)

    task = result["tasks"][0]

    assert task["title"] == ""
    assert task["description"] == ""
    assert task["questions"] == []


@pytest.mark.unit
def test_strip_html_removes_tags():
    html = "<p>Hello <b>world</b></p>"

    result = strip_html(html)

    assert result == "Hello world"


@pytest.mark.unit
def test_strip_html_nested_tags():
    html = "<div><p><b>Text</b></p></div>"

    result = strip_html(html)

    assert result == "Text"


@pytest.mark.unit
def test_strip_html_line_breaks():
    html = "Line1<br>Line2"

    result = strip_html(html)

    assert result == "Line1\nLine2"


@pytest.mark.unit
def test_strip_html_empty():
    assert strip_html("") == ""


@pytest.mark.unit
def test_strip_html_none():
    assert strip_html(None) == ""


@pytest.mark.unit
def test_strip_html_strips_whitespace():
    html = "<p>  Hello   world  </p>"

    result = strip_html(html)

    assert result == "Hello world"


@pytest.mark.unit
def test_parse_api_strips_html_description():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "<p>Hello <b>world</b></p>",
                    "questions": []
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["description"] == "Hello world"


@pytest.mark.unit
def test_parse_api_strips_html_questions():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        {"question": "<p>What is <b>this</b>?</p>"}
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["questions"][0]["question"] == "What is this?"


@pytest.mark.unit
def test_parse_api_strips_html_hint():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        {
                            "question": "Q1",
                            "hint": "<p>Use <b>nmap</b></p>",
                            "progress": {"submission": None}
                        }
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    hint = result["tasks"][0]["questions"][0]["hint"]

    assert hint == "Use nmap"


@pytest.mark.unit
def test_strip_html_normalizes_spaces():
    html = "<p>Hello    world</p>"

    result = strip_html(html)

    assert result == "Hello world"


@pytest.mark.unit
def test_strip_html_normalizes_newlines():
    html = "<p>Line1</p><p>Line2</p>"

    result = strip_html(html)

    assert result == "Line1\nLine2"


@pytest.mark.unit
def test_strip_html_trims_whitespace():
    html = "<p>   Hello world   </p>"

    result = strip_html(html)

    assert result == "Hello world"


@pytest.mark.unit
def test_parse_api_empty_hint_becomes_none():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        {
                            "question": "Q1",
                            "hint": "",
                            "progress": {"submission": None}
                        }
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    hint = result["tasks"][0]["questions"][0]["hint"]

    assert hint is None


@pytest.mark.unit
def test_parse_api_whitespace_hint_becomes_none():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        {
                            "question": "Q1",
                            "hint": "   ",
                            "progress": {"submission": None}
                        }
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["questions"][0]["hint"] is None


@pytest.mark.unit
def test_parse_api_normalizes_question():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        {
                            "question": "<p>What   is   this?</p>",
                            "progress": {"submission": None}
                        }
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["questions"][0]["question"] == "What is this?"


@pytest.mark.unit
def test_parse_api_normalizes_description():
    raw = {
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "<p>Hello   world</p>",
                    "questions": []
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["description"] == "Hello world"


@pytest.mark.unit
def test_parse_api_data_not_list():
    raw = {"tasks": {"data": "invalid"}}
    result = parse_api(raw)

    assert result["tasks"] == []


@pytest.mark.unit
def test_parse_api_skips_invalid_tasks():
    raw = {"tasks": {"data": ["bad", 123, None]}}
    result = parse_api(raw)

    assert result["tasks"] == []


@pytest.mark.unit
def test_parse_api_questions_not_list():
    raw = {
        "tasks": {
            "data": [{"questions": "oops"}]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["questions"] == []


@pytest.mark.unit
def test_parse_api_skips_invalid_questions():
    raw = {
        "tasks": {
            "data": [{
                "questions": ["bad", 123]
            }]
        }
    }

    result = parse_api(raw)

    assert result["tasks"][0]["questions"] == []


@pytest.mark.unit
def test_parse_api_returns_complete_contract():
    raw = {
        "room_name": "Room",
        "tasks": {
            "data": []
        }
    }

    result = parse_api(raw)

    assert set(result.keys()) == {
        "room_name",
        "tasks",
        "path",
        "topic",
        "difficulty",
        "summary",
        "code",
        "hero_image",
        "icon"
    }
    assert isinstance(result["room_name"], str)
    assert isinstance(result["tasks"], list)
    assert isinstance(result["path"], str | None)
    assert isinstance(result["topic"], str | None)
    assert isinstance(result["difficulty"], str | None)
    assert isinstance(result["summary"], str)
    assert isinstance(result["code"], str)
    assert isinstance(result["hero_image"], str)
    assert isinstance(result["icon"], str)


@pytest.mark.unit
def test_parse_api_task_contract():
    raw = {
        "room_name": "Room",
        "tasks": {
            "data": [{}]
        }
    }

    result = parse_api(raw)
    task = result["tasks"][0]

    assert set(task.keys()) == {"title", "description", "questions", "images"}
    assert isinstance(task["title"], str)
    assert isinstance(task["description"], str)
    assert isinstance(task["questions"], list)


@pytest.mark.unit
def test_parse_api_question_contract():
    raw = {
        "room_name": "Room",
        "tasks": {
            "data": [
                {
                    "questions": [{}]
                }
            ]
        }
    }

    result = parse_api(raw)
    question = result["tasks"][0]["questions"][0]

    assert set(question.keys()) == {"question", "answer", "hint"}
    assert isinstance(question["question"], str)
    assert question["answer"] is None or isinstance(question["answer"], str)
    assert question["hint"] is None or isinstance(question["hint"], str)


@pytest.mark.unit
def test_parse_api_never_returns_none_strings():
    raw = {
        "room_name": None,
        "tasks": {
            "data": [
                {
                    "title": None,
                    "description": None,
                    "questions": [
                        {"question": None}
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    assert result["room_name"] == ""
    task = result["tasks"][0]

    assert task["title"] == ""
    assert task["description"] == ""
    assert task["questions"][0]["question"] == ""


@pytest.mark.unit
def test_parse_api_handles_completely_invalid_input():
    raw = {}

    result = parse_api(raw)

    assert result == {
        "room_name": "",
        "tasks": [],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }


@pytest.mark.unit
def test_parse_api_output_schema_is_stable():
    raw = {"room_name": "Room", "tasks":{"data": []}}
    result = parse_api(raw)

    assert result == {
        "room_name": "Room",
        "tasks": [],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    
@pytest.mark.unit
def test_parse_api_contract_types():
    raw = {
        "name": None,
        "tasks": {
            "data": [
                {
                    "title": None,
                    "description": None,
                    "questions": [
                        {
                            "question": None,
                            "hint": None,
                            "progress": {}
                        }
                    ]
                }
            ]
        }
    }

    result = parse_api(raw)

    assert isinstance(result["room_name"], str)

    task = result["tasks"][0]
    assert isinstance(task["title"], str)
    assert isinstance(task["description"], str)

    q = task["questions"][0]
    assert isinstance(q["question"], str)
    assert q["answer"] is None or isinstance(q["answer"], str)
    assert q["hint"] is None or isinstance(q["hint"], str)


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_start(mock_logger):
    parse_api({})

    mock_logger.info.assert_any_call(
        "Parsing API response"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_room_name(mock_logger):
    parse_api({
        "room_name": "Test Room",
        "tasks": {}
    })

    mock_logger.info.assert_any_call(
        "Parsing room: %s",
        "Test Room"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_task_count(mock_logger):
    parse_api({
        "room_name": "Room",
        "tasks": {
            "data": [
                {},
                {}
            ]
        }
    })

    mock_logger.info.assert_any_call(
        "Found %d raw tasks",
        2
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_invalid_task(mock_logger):
    parse_api({
        "tasks": {
            "data": [
                "not-a-dict"
            ]
        }
    })

    mock_logger.warning.assert_called_with(
        "Skipping invalid task entry"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_invalid_question(mock_logger):
    parse_api({
        "tasks": {
            "data": [
                {
                    "title": "Task",
                    "description": "",
                    "questions": [
                        "bad-question"
                    ]
                }
            ]
        }
    })

    mock_logger.warning.assert_called_with(
        "Skipping invalid question entry"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_task_title(mock_logger):
    parse_api({
        "tasks": {
            "data": [
                {
                    "title": "Enumeration",
                    "description": "",
                    "questions": []
                }
            ]
        }
    })

    mock_logger.info.assert_any_call(
        "Parsed task: %s",
        "Enumeration"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_completion(mock_logger):
    parse_api({
        "tasks": {
            "data": []
        }
    })

    mock_logger.info.assert_any_call(
        "Finished parsing %d tasks",
        0
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_invalid_room_name(mock_logger):
    raw = {
        "room_name": 123,
        "tasks": {"data": []},
        "details": {}
    }

    result = parse_api(raw)

    assert result["room_name"] == ""

    mock_logger.warning.assert_any_call(
        "Room name missing or invalid"
    )


@pytest.mark.unit
@patch("thm2org.parser.logger")
def test_parse_api_logs_invalid_tasks_data(mock_logger):
    raw = {
        "room_name": "Test Room",
        "tasks": {
            "data": "not-a-list"
        },
        "details": {}
    }

    result = parse_api(raw)

    assert result["tasks"] == []

    mock_logger.warning.assert_any_call(
        "Data list missing or invalid",
    )


@pytest.mark.unit
def test_parse_task_image_urls():
    raw = {
        "room_name": "Test Room",
        "tasks": {
            "data": [
                {
                    "title": "Task One",
                    "description": """
                    <p>Hello</p>
                    <img src="https://example.com/image1.png">
                    <img src="https://example.com/image2.jpg">
                    """,
                    "questions": [],
                }
            ]
        },
        "details": {},
    }

    result = parse_api(raw)

    task = result["tasks"][0]

    assert task["images"] == [
        "https://example.com/image1.png",
        "https://example.com/image2.jpg",
    ]
