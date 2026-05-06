import pytest
from thm2org.formatter import format_output
from thm2org.types import RoomDict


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
                "questions": []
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

    assert "* Task: Task 1" in result
    assert "Desc" in result


@pytest.mark.unit
def test_formatter_includes_description():
    data: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Learn things",
                "questions": []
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
                ]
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
                ]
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
                "questions": []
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

    assert "\n\n* Task: Task 1" in result

