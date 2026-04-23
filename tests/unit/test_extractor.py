import pytest
from thm2org.extractor import extract_room, fetch_room_data, extract_tasks_from_response
from unittest.mock import patch, MagicMock


@pytest.mark.unit
def test_extract_tasks_valid_response():
    result = extract_tasks_from_response(
        url="https://tryhackme.com/api/v2/rooms/tasks",
        status=200,
        json_data={"data": ["task1"]}
    )

    assert result == {"data": ["task1"]}
    

@pytest.mark.unit
def test_extract_tasks_wrong_url():
    result = extract_tasks_from_response(
        url="https://tryhackme.com/api/v2/other",
        status=200,
        json_data={"data": ["task1"]}
    )

    assert result == {}


@pytest.mark.unit
def test_extract_tasks_bad_status():
    result = extract_tasks_from_response(
        url="https://tryhackme.com/api/v2/rooms/tasks",
        status=404,
        json_data={"data": ["task1"]}
    )

    assert result == {}


@pytest.mark.unit
def test_extract_tasks_invalid_json():
    result = extract_tasks_from_response(
        url="https://tryhackme.com/api/v2/rooms/tasks",
        status=200,
        json_data=None
    )

    assert result == {}


@pytest.mark.unit
def test_extract_room_returns_dict():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:
            
            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "", "tasks": []}
            
            result = extract_room("https://tryhackme.com/room/test", headless=True)

            assert isinstance(result, dict)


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
def test_extract_room_task_structure():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        with patch("thm2org.extractor.parse_api") as mock_parse:

            mock_fetch.return_value = {"tasks": []}
            mock_parse.return_value = {"room_name": "Test", "tasks": []}
        
            result = extract_room("https://tryhackme.com/room/test", True)

            if result["tasks"]:
                task = result["tasks"][0]

                assert "title" in task
                assert "description" in task
                assert "questions" in task


@pytest.mark.unit
def test_extract_room_question_structure():
    with patch("thm2org.extractor.fetch_room_data") as mock_fetch:
        
        mock_fetch.return_value = {"tasks": []}
        
        result = extract_room("https://tryhackme.com/room/test", True)

        if result["tasks"]:
            questions = result["tasks"][0]["questions"]

            if questions:
                assert "question" in questions[0]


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
    mock_response = MagicMock()
    mock_response.url = "https://tryhackme.com/api/v2/rooms/tasks?roomCode=test"
    mock_response.status = 200
    mock_response.json.return_value = {"tasks": ["task1"]}

    # Capture the callback passed to page.on("response", ...)
    handlers = {}

    def on(event, handler):
        handlers[event] = handler

    def goto(*args, **kwargs):
        _ = args, kwargs
        handlers["response"](mock_response)

    mock_page = MagicMock()
    mock_page.on.side_effect = on
    mock_page.goto.side_effect = goto

    mock_context = MagicMock()
    mock_context.new_page.return_value = mock_page

    mock_browser = MagicMock()
    mock_browser.new_context.return_value = mock_context

    mock_playwright = MagicMock()
    mock_playwright.chromium.launch.return_value = mock_browser

    with patch("thm2org.extractor.sync_playwright") as mock_sync:
        mock_sync.return_value.__enter__.return_value = mock_playwright

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {"tasks": ["task1"]}


@pytest.mark.unit
def test_fetch_room_data_returns_empty_if_no_match():
    mock_page = MagicMock()

    mock_context = MagicMock()
    mock_context.new_page.return_value = mock_page

    mock_browser = MagicMock()
    mock_browser.new_context.return_value = mock_context

    mock_playwright = MagicMock()
    mock_playwright.chromium.launch.return_value = mock_browser

    with patch("thm2org.extractor.sync_playwright") as mock_sync:
        mock_sync.return_value.__enter__.return_value = mock_playwright

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {}


@pytest.mark.unit
def test_fetch_room_data_handles_invalid_json():
    mock_response = MagicMock()
    mock_response.url = "https://tryhackme.com/api/v2/rooms/tasks"
    mock_response.json.side_effect = Exception("bad json")

    handlers = {}

    def on(event, handler):
        handlers[event] = handler

    def goto(*args, **kwargs):
        _ = args, kwargs
        handlers["response"](mock_response)

    mock_page = MagicMock()
    mock_page.on.side_effect = on
    mock_page.goto.side_effect = goto

    mock_context = MagicMock()
    mock_context.new_page.return_value = mock_page

    mock_browser = MagicMock()
    mock_browser.new_context.return_value = mock_context

    mock_playwright = MagicMock()
    mock_playwright.chromium.launch.return_value = mock_browser

    with patch("thm2org.extractor.sync_playwright") as mock_sync:
        mock_sync.return_value.__enter__.return_value = mock_playwright

        result = fetch_room_data("https://tryhackme.com/room/test", True)

        assert result == {}
