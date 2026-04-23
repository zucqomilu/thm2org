import pytest
from thm2org.extractor import extract_room, fetch_room_data, extract_room_tasks
from unittest.mock import patch
from types import SimpleNamespace


@pytest.mark.unit
def test_extract_room_tasks_valid():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=lambda: {"data": ["task1"]}
        )
    ]

    result = extract_room_tasks(responses)

    assert result == {"data": ["task1"]}


@pytest.mark.unit
def test_extract_room_tasks_ignores_wrong_url():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/wrong/url",
            status=200,
            json=lambda: {"data": ["task1"]}
        )
    ]

    result = extract_room_tasks(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_bad_status():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=404,
            json=lambda: {"data": ["task1"]}
        )
    ]

    result = extract_room_tasks(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_invalid_json():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=lambda: {"bad json"}
        )
    ]

    result = extract_room_tasks(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_returns_first_valid_match():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=lambda: {"data": ["first"]}
        ),
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=lambda: {"data": ["second"]}
        ),
    ]

    result = extract_room_tasks(responses)

    assert result == {"data": ["first"]}


@pytest.mark.unit
def test_extract_room_tasks_ignores_non_dict_json():
    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=lambda: ["not", "a", "dict"]
        )
    ]

    result = extract_room_tasks(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_returns_dict():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:
            
            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "", "tasks": []}
            
            result = extract_room("https://tryhackme.com/room/test", headless=True)

            assert result == {"room_name": "", "tasks": []}


@pytest.mark.unit
def test_extract_room_has_required_keys():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "Test", "tasks": []}
        
            result = extract_room("https://tryhackme.com/room/test", True)
        
            assert "room_name" in result
            assert "tasks" in result


@pytest.mark.unit
def test_extract_room_tasks_is_list():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "", "tasks": []}
            
            result = extract_room("https://tryhackme.com/room/test", True)

            assert isinstance(result["tasks"], list)


@pytest.mark.unit
def test_extract_room_task_structure_empty():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "Test", "tasks": []}

            result = extract_room("https://tryhackme.com/room/test", True)

            assert result["tasks"] == []


@pytest.mark.unit
def test_extract_room_task_structure_non_empty():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {
                "room_name": "Test",
                "tasks": [
                    {
                        "title": "Task 1",
                        "description": "Desc",
                        "questions": []
                    }
                ]
            }

            result = extract_room("https://tryhackme.com/room/test", True)

            task = result["tasks"][0]

            assert "title" in task
            assert "description" in task
            assert "questions" in task


@pytest.mark.unit
def test_extract_room_question_structure():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {
                "room_name": "Test",
                "tasks": [
                    {
                        "title": "Task",
                        "description": "",
                        "questions": [{"question": "Q1"}]
                    }
                ]
            }

            result = extract_room("https://tryhackme.com/room/test", True)

            question = result["tasks"][0]["questions"][0]

            assert "question" in question


@pytest.mark.unit
def test_extract_room_invalid_url():
    with pytest.raises(ValueError):
        extract_room("invalid-url", True)


@pytest.mark.unit
def test_extract_room_accepts_headless_flag():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        
        mock_fetch.return_value = {"tasks": []}
        
        result = extract_room("https://tryhackme.com/room/test", False)

        assert isinstance(result, dict)

    
@pytest.mark.unit
def test_extract_room_uses_fetch_and_parse():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "Test", "tasks": []}

            result = extract_room("https://tryhackme.com/room/test", True)

            mock_fetch.assert_called_once()
            mock_parse.assert_called_once()

            assert result["room_name"] == "Test"
        

@pytest.mark.unit
def test_fetch_room_data_extracts_api_response():
    with patch("thm2org.extractor.collect_responses") as mock_collect:
        class FakeResponse:
            def __init__(self):
                self.url = "https://tryhackme.com/api/v2/rooms/tasks"
                self.status = 200

            def json(self):
                return {"data": ["task1"]}

        mock_collect.return_value = [FakeResponse()]

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {"data": ["task1"]}


@pytest.mark.unit
def test_fetch_room_data_returns_empty_if_no_match():
    with patch("thm2org.extractor.collect_responses") as mock_collect:
        mock_collect.return_value = []

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {}
        

@pytest.mark.unit
def test_fetch_room_data_handles_invalid_json():
    with patch("thm2org.extractor.collect_responses") as mock_collect:

        class FakeResponse:
            def __init__(self):
                self.url = "https://tryhackme.com/api/v2/rooms/tasks"
                self.status = 200

            def json(self):
                raise Exception("bad json")

        mock_collect.return_value = [FakeResponse()]

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {}
