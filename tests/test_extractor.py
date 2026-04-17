import pytest
from thm2org.extractor import extract_room, parse_dom
from unittest.mock import patch


def test_extract_room_returns_dict():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", headless=True)

        assert isinstance(result, dict)


def test_extract_room_has_required_keys():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", True)

        assert "room_name" in result
        assert "tasks" in result


def test_extract_room_tasks_is_list():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", True)

        assert isinstance(result["tasks"], list)


def test_extract_room_task_structure():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", True)

        if result["tasks"]:
            task = result["tasks"][0]

            assert "title" in task
            assert "description" in task
            assert "questions" in task


def test_extract_room_question_structure():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", True)

        if result["tasks"]:
            questions = result["tasks"][0]["questions"]

            if questions:
                assert "question" in questions[0]


def test_extract_room_invalid_url():
    with pytest.raises(ValueError):
        extract_room("invalid-url", True)


def test_extract_room_accepts_headless_flag():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        mock_fetch.return_value = "<html></html>"
        
        result = extract_room("https://tryhackme.com/room/test", False)

        assert isinstance(result, dict)

    
def test_parse_dom_extracts_room_name():
    html = """
    <html>
        <h1>Test Room</h1>
    </html>
    """

    result = parse_dom(html)

    assert result["room_name"] == "Test Room"


def test_parse_dom_extracts_tasks():
    html = """
    <div class="task">
        <h2>Task 1</h2>
    </div>
    """

    result = parse_dom(html)

    assert result["tasks"][0]["title"] == "Task 1"


def test_parse_dom_extracts_questions():
    html = """
    <div class="task">
        <h2>Task 1</h2>
        <p class="question">What is X?</p>
    </div>
    """

    result = parse_dom(html)

    assert result["tasks"][0]["questions"][0]["question"] == "What is X?"


def test_extract_room_uses_fetch_and_parse():
    with patch("thm2org.extractor.fetch_page") as mock_fetch:
        with patch("thm2org.extractor.parse_dom") as mock_parse:

            mock_fetch.return_value = "<html></html>"
            mock_parse.return_value = {"room_name": "Test", "tasks": []}

            result = extract_room("https://tryhackme.com/room/test", True)

            mock_fetch.assert_called_once()
            mock_parse.assert_called_once()

            assert result["room_name"] == "Test"
