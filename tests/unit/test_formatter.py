import pytest
from thm2org.formatter import format_output
from thm2org.types import RoomDict
from unittest.mock import patch

@pytest.mark.unit
def test_formatter_includes_title():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "#+TITLE: Test Room" in result


@pytest.mark.unit
def test_formatter_includes_task_title():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Desc",
                "questions": [],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "* Task 1: Task 1" in result
    assert "Desc" in result


@pytest.mark.unit
def test_formatter_includes_description():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Learn things",
                "questions": [],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "Learn things" in result


@pytest.mark.unit
def test_formatter_includes_questions():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "",
                "questions": [
                    {
                        "question": "What is X?",
                        "hint": "",
                        "answer": ""
                     }
                ],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "** Question" in result
    assert "What is X?" in result


@pytest.mark.unit
def test_formatter_includes_answer_and_notes():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "",
                "questions": [
                    {
                        "question": "What is X?",
                        "hint": "",
                        "answer": ""
                     }
                ],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "*Answer:*" not in result
    assert "- Hint" not in result


@pytest.mark.unit
def test_formatter_spacing():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Desc",
                "questions": [],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    result = format_output(data)

    assert "\n\n* Task 1: Task 1" in result


@pytest.mark.unit
@patch("thm2org.formatter.logger")
def test_format_output_logs_room_name(mock_logger):
    room: RoomDict = {
        "room_name": "Test Room",
        "tasks": [],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    format_output(room)

    mock_logger.info.assert_any_call(
        "Formatting room: %s",
        "Test Room"
    )


@pytest.mark.unit
@patch("thm2org.formatter.logger")
def test_format_output_logs_task_count(mock_logger):
    room: RoomDict = {
        "room_name": "Test",
        "tasks": [
            {"title": "Task 1", "description": "Desc", "questions": [], "images": [], "local_images": []},
            {"title": "Task 2", "description": "Desc", "questions": [], "images": [], "local_images": []},
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    format_output(room)

    mock_logger.info.assert_any_call(
        "Formatting %d tasks",
        2
    )


@pytest.mark.unit
@patch("thm2org.formatter.logger")
def test_format_output_logs_task_title(mock_logger):
    room: RoomDict = {
        "room_name": "Test",
        "tasks": [
            {
                "title": "Enumeration",
                "description": "Desc",
                "questions": [],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    format_output(room)

    mock_logger.info.assert_any_call(
        "Formatting task: %s",
        "Enumeration"
    )


@pytest.mark.unit
@patch("thm2org.formatter.logger")
def test_format_output_logs_question_count(mock_logger):
    room: RoomDict = {
        "room_name": "Test",
        "tasks": [
            {
                "title": "Task",
                "description": "Desc",
                "questions": [
                    {"question": "Q1", "answer": "ans", "hint": "hint"},
                    {"question": "Q2", "answer": "ans", "hint": "hint"}
                ],
                "images": [],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    format_output(room)

    mock_logger.info.assert_any_call(
        "Formatting %d questions",
        2
    )


@pytest.mark.unit
@patch("thm2org.formatter.logger")
def test_format_output_logs_completion(mock_logger):
    room: RoomDict = {
        "room_name": "Test Room",
        "tasks": [],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    format_output(room)

    mock_logger.info.assert_any_call(
        "Finished formatting room: %s",
        "Test Room"
    )
