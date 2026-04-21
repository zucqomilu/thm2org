import pytest
from thm2org.formatter import format_output


@pytest.mark.unit
def test_formatter_includes_title():
    data = {
        "room_name": "Test Room",
        "tasks": []
    }

    result = format_output(data, "org")

    assert "#+TITLE: Test Room" in result


@pytest.mark.unit
def test_formatter_includes_task_title():
    data = {
        "room_name": "Test Room",
        "tasks": [
            {"title": "Task 1", "description": "", "questions": []}
        ]
    }

    result = format_output(data, "org")

    assert "* Task 1" in result


@pytest.mark.unit
def test_formatter_includes_description():
    data = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Learn things",
                "questions": []
            }
        ]
    }

    result = format_output(data, "org")

    assert "Learn things" in result


@pytest.mark.unit
def test_formatter_includes_questions():
    data = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "",
                "questions": [
                    {"question": "What is X?"}
                ]
            }
        ]
    }

    result = format_output(data, "org")

    assert "** What is X?" in result


@pytest.mark.unit
def test_formatter_includes_answer_and_notes():
    data = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "",
                "questions": [
                    {"question": "What is X?"}
                ]
            }
        ]
    }

    result = format_output(data, "org")

    assert "*** Answer" in result
    assert "*** Notes" in result


@pytest.mark.unit
def test_formatter_spacing():
    data = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Desc",
                "questions": []
            }
        ]
    }

    result = format_output(data, "org")

    assert "\n\n* Task 1" in result
