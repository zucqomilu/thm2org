import pytest
from thm2org.extractor import extract_room, fetch_room_data, extract_room_tasks, extract_room_details, dump_room_fixture
from thm2org.auth import is_valid_room_data, is_valid_url
from unittest.mock import patch, MagicMock
from thm2org.extractor import collect_responses
from thm2org.config import STORAGE_STATE


@pytest.fixture
def sample_room():
    return {
        "room_name": "Windows CLI Basics",
        "tasks": []
    }


@pytest.fixture
def mock_collect():
    with patch("thm2org.extractor.collect_responses") as mock:
        yield mock


def fixture_path(tmp_path, filename):
    return tmp_path / "tests" / "fixtures" / "api" / filename


def make_response(data, status=200, url="https://tryhackme.com/api/v2/rooms/tasks"):
    return {
        "url": url,
        "status": status,
        "data": data
    }


def make_bad_response():
    def bad_json():
        raise Exception("bad json")

    return {
        "url": "https://tryhackme.com/api/v2/rooms/tasks",
        "status": 200,
        "data": bad_json
    }


def make_valid_task(title="Task 1"):
    return {
        "title": title,
        "description": "Desc",
        "questions": []
    }


@pytest.mark.unit
def test_is_valid_url_valid():
    assert is_valid_url("https://tryhackme.com/room/test") is True


@pytest.mark.unit
def test_is_valid_url_invalid_scheme():
    assert is_valid_url("ftp://tryhackme.com/room/test") is False


@pytest.mark.unit
def test_is_valid_url_missing_scheme():
    assert is_valid_url("tryhackme.com/room/test") is False

    
@pytest.mark.unit
def test_is_valid_url_missing_netloc():
    assert is_valid_url("https:///room/test") is False


@pytest.mark.unit
def test_extract_room_tasks_valid():
    result = extract_room_tasks([make_response({"data": [make_valid_task()]})])

    assert result == {"data": [make_valid_task()]}


@pytest.mark.unit
def test_extract_room_tasks_ignores_wrong_url():
    result = extract_room_tasks([make_response({"data": ["task1"]}, url="https://tryhackme.com/wrong/url")])

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_bad_status():
    result = extract_room_tasks([make_response({"data": ["task1"]}, status=404)])

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_invalid_json():
    result = extract_room_tasks([make_bad_response()])

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_missing_data_key():
    result = extract_room_tasks([make_response({"not_data": []})])

    assert result == {}


@pytest.mark.unit
def test_extract_room_tasks_stops_after_first_valid():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": {"data": [make_valid_task("first")]}
        },
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": {"data": [make_valid_task("second")]}
        },
    ]

    result = extract_room_tasks(responses)

    assert result["data"][0]["title"] == "first"


@pytest.mark.unit
def test_extract_room_tasks_returns_first_valid_match():
    responses = [
        make_response({"data": [make_valid_task("first")]}),
        make_response({"data": [make_valid_task("second")]})
    ]

    result = extract_room_tasks(responses)

    assert result == {"data": [make_valid_task("first")]}


@pytest.mark.unit
def test_extract_room_tasks_ignores_non_dict_json():
    result = extract_room_tasks([make_response(["not", "a", "dict"])])

    assert result == {}


@pytest.mark.unit
def test_extract_room_returns_dict(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]

    result = extract_room("https://tryhackme.com/room/test", True)

    assert isinstance(result, dict)


@pytest.mark.unit
def test_extract_room_has_required_keys(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]
    
    result = extract_room("https://tryhackme.com/room/test", True)
        
    assert "room_name" in result
    assert "tasks" in result


@pytest.mark.unit
def test_extract_room_tasks_is_list(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]
            
    result = extract_room("https://tryhackme.com/room/test", True)

    tasks = result["tasks"]["data"]
    assert isinstance(tasks, list)


@pytest.mark.unit
def test_extract_room_task_structure_empty(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]

    result = extract_room("https://tryhackme.com/room/test", True)
    
    assert result["tasks"]["data"] == []


@pytest.mark.unit
def test_extract_room_task_structure_non_empty(mock_collect):
    data = {
        "data": [
            {
                "title": "Task 1",
                "description": "Desc",
                "questions": []
            }
        ]
    }
        
    mock_collect.return_value = [make_response(data)]

    result = extract_room("https://tryhackme.com/room/test", True)

    task = result["tasks"]["data"][0]

    assert task["title"] == "Task 1"
    assert task["description"] == "Desc"
    assert isinstance(task["questions"], list)


@pytest.mark.unit
def test_extract_room_question_structure(mock_collect):
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": [
                    {"question": "Q1"}
                ]
            }
        ]
    }
        
    mock_collect.return_value = [make_response(data)]

    result = extract_room("https://tryhackme.com/room/test", True)

    question = result["tasks"]["data"][0]["questions"][0]

    assert "question" in question


@pytest.mark.unit
def test_extract_room_invalid_url():
    with pytest.raises(ValueError):
        extract_room("invalid-url", True)


@pytest.mark.unit
def test_extract_room_accepts_headless_flag(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]
        
    result = extract_room("https://tryhackme.com/room/test", False)

    assert isinstance(result, dict)


@pytest.mark.unit    
def test_extract_room_passes_headless_flag(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]  # ✅ VALID SESSION
    
    extract_room("https://tryhackme.com/room/test", False)

    mock_collect.assert_called_once_with(
        "https://tryhackme.com/room/test",
        False
    )

    
@pytest.mark.unit
def test_extract_room_returns_raw_data(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]

    result = extract_room("https://tryhackme.com/room/test", True)

    assert result["room_name"] == ""
    assert "data" in result["tasks"]
        

@pytest.mark.unit
def test_fetch_room_data_extracts_api_response(mock_collect):
    mock_collect.return_value = [make_response({"data": [make_valid_task()]})]

    result = fetch_room_data("https://tryhackme.com/room/test", True)

    assert result == {
        "tasks": {
            "data": [make_valid_task()]
        },
        "details": {},
        "room_name": ""
    }


@pytest.mark.unit
def test_fetch_room_data_returns_empty_if_no_match(mock_collect):
    mock_collect.return_value = []

    with pytest.raises(RuntimeError):
        fetch_room_data("https://tryhackme.com/room/test", True)
        

@pytest.mark.unit
def test_fetch_room_data_handles_invalid_json(mock_collect):
    mock_collect.return_value = [make_bad_response()]

    with pytest.raises(RuntimeError):
        fetch_room_data("https://tryhackme.com/room/test", True)


@pytest.mark.unit
def test_is_valid_room_data_valid():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "Desc",
                "questions": [
                    {
                        "question": "Q1",
                        "hint": None,
                        "progress": {"submission": None}
                    }
                ]
            }
        ]
    }

    assert is_valid_room_data(data) is True


@pytest.mark.unit
def test_is_valid_room_data_missing_title():
    data = {
        "data": [
            {
                "description": "Desc",
                "questions": []
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_is_valid_room_data_invalid_questions():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "Desc",
                "questions": "not-a-list"
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_fetch_room_data_raises_on_expired_session(mock_collect):
    mock_collect.return_value = [
        make_response({}, status=401)
    ]

    with pytest.raises(RuntimeError):
        fetch_room_data("https://tryhackme.com/room/test", True)


@pytest.mark.unit
def test_extract_room_details_returns_title():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details?roomCode=testroom",
            "status": 200,
            "data": {
                "data": {
                    "title": "Test Room"
                }
            }
        }
    ]

    result = extract_room_details(responses)

    assert result["room_name"] == "Test Room"


@pytest.mark.unit
def test_extract_room_details_missing_name():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details?roomCode=testroom",
            "status": 200,
            "data": {"data": {}}
        }
    ]

    result = extract_room_details(responses)

    assert result["room_name"] == ""


@pytest.mark.unit
def test_extract_room_details_ignores_wrong_url():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": {}
        }
    ]

    result = extract_room_details(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_details_stops_after_first_valid():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details?roomCode=testroom",
            "status": 200,
            "data": {"data": {"title": "First"}}
        },
        {
            "url": "https://tryhackme.com/api/v2/rooms/details?roomCode=testroom",
            "status": 200,
            "data": {"data": {"title": "Second"}}
        }
    ]

    result = extract_room_details(responses)

    assert result["room_name"] == "First"


@pytest.mark.unit
def test_extract_room_details_ignores_non_dict_data():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": "bad"
        }
    ]

    result = extract_room_details(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_details_ignores_non_dict_inner_data():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": {
                "data": "bad"
            }
        }
    ]

    result = extract_room_details(responses)

    assert result == {}


@pytest.mark.unit
def test_extract_room_details_ignores_bad_status():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 404,
            "data": {}
        }
    ]

    result = extract_room_details(responses)

    assert result == {}


@pytest.mark.unit
@patch("thm2org.extractor.sync_playwright")
@patch("thm2org.extractor.Path.exists")
def test_collect_responses(mock_exists, mock_playwright):
    mock_exists.return_value = False

    mock_response = MagicMock()
    mock_response.url = "https://tryhackme.com/api/v2/rooms/tasks"
    mock_response.status = 200
    mock_response.json.return_value = {"data": []}

    mock_page = MagicMock()
    mock_context = MagicMock()
    mock_browser = MagicMock()

    mock_context.new_page.return_value = mock_page
    mock_browser.new_context.return_value = mock_context

    mock_p = MagicMock()
    mock_p.chromium.launch.return_value = mock_browser

    mock_playwright.return_value.__enter__.return_value = mock_p

    captured_handler = None

    def capture_event(_, handler):
        nonlocal captured_handler
        captured_handler = handler

    mock_page.on.side_effect = capture_event

    result = collect_responses(
        "https://tryhackme.com/room/test",
        True
    )

    assert captured_handler is not None

    captured_handler(mock_response)

    assert result == [
        {
            "url": mock_response.url,
            "status": 200,
            "data": {"data": []}
        }
    ]

    mock_browser.close.assert_called_once()


@pytest.mark.unit
@patch("thm2org.extractor.sync_playwright")
@patch("thm2org.extractor.Path.exists")
def test_collect_responses_handles_bad_json(
    mock_exists,
    mock_playwright
):
    mock_exists.return_value = False

    mock_response = MagicMock()
    mock_response.url = "https://tryhackme.com/api/v2/rooms/tasks"
    mock_response.status = 200
    mock_response.json.side_effect = Exception("bad json")

    mock_page = MagicMock()
    mock_context = MagicMock()
    mock_browser = MagicMock()

    mock_context.new_page.return_value = mock_page
    mock_browser.new_context.return_value = mock_context

    mock_p = MagicMock()
    mock_p.chromium.launch.return_value = mock_browser

    mock_playwright.return_value.__enter__.return_value = mock_p

    captured_handler = None

    def capture_event(_, handler):
        nonlocal captured_handler
        captured_handler = handler

    mock_page.on.side_effect = capture_event

    result = collect_responses(
        "https://tryhackme.com/room/test",
        True
    )

    assert captured_handler is not None

    captured_handler(mock_response)

    assert result == []


@pytest.mark.unit
@patch("thm2org.extractor.sync_playwright")
@patch("thm2org.extractor.Path.exists")
def test_collect_responses_uses_storage_state(
    mock_exists,
    mock_playwright
):
    mock_exists.return_value = True

    mock_page = MagicMock()
    mock_context = MagicMock()
    mock_browser = MagicMock()

    mock_context.new_page.return_value = mock_page
    mock_browser.new_context.return_value = mock_context

    mock_p = MagicMock()
    mock_p.chromium.launch.return_value = mock_browser

    mock_playwright.return_value.__enter__.return_value = mock_p

    collect_responses(
        "https://tryhackme.com/room/test",
        True
    )

    mock_browser.new_context.assert_called_once_with(
        storage_state=STORAGE_STATE
    )


@patch("thm2org.extractor.logger")
def test_extract_room_details_logs_room_name(mock_logger):
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": {
                "data": {
                    "title": "Test Room"
                }
            }
        }
    ]

    extract_room_details(responses)

    mock_logger.info.assert_called_with(
        "Extracted room details: %s",
        "Test Room"
    )


@patch("thm2org.extractor.logger")
def test_extract_room_details_logs_missing_data(mock_logger):
    extract_room_details([])

    mock_logger.warning.assert_called_with(
        "No room details found in responses"
    )


@patch("thm2org.extractor.logger")
def test_extract_room_tasks_logs_task_count(mock_logger):
    data = {
        "data": [
            make_valid_task()
        ]
    }

    extract_room_tasks([
        make_response(data)
    ])

    mock_logger.info.assert_called_with(
        "Extracted %d tasks",
        1
    )


@patch("thm2org.extractor.logger")
def test_extract_room_tasks_logs_no_tasks(mock_logger):
    extract_room_tasks([])

    mock_logger.warning.assert_called_with(
        "No valid task data found"
    )


@patch("thm2org.extractor.logger")
@patch("thm2org.extractor.collect_responses")
def test_fetch_room_data_logs_session_expired(
    mock_collect,
    mock_logger
):
    mock_collect.return_value = []

    with pytest.raises(RuntimeError):
        fetch_room_data(
            "https://tryhackme.com/room/test",
            True
        )

    mock_logger.error.assert_called_with(
        "TryHackMe session expired"
    )


@patch("thm2org.extractor.logger")
def test_extract_room_logs_invalid_url(mock_logger):
    with pytest.raises(ValueError):
        extract_room("bad-url", True)

    mock_logger.error.assert_called_with(
        "Invalid room URL: %s",
        "bad-url"
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw, expected",
    [
        (
            {"room_name": "Windows CLI Basics"},
            "windows_cli_basics_raw.json",
        ),
        (
            {"room_name": "Packets & Frames"},
            "packets_and_frames_raw.json",
        ),
        (
            {},
            "unknown-room_raw.json",
        ),
    ],
)
def test_dump_room_fixture(tmp_path, monkeypatch, raw, expected):
    monkeypatch.chdir(tmp_path)

    dump_room_fixture(raw)

    path = fixture_path(tmp_path, expected)

    assert path.exists()


@pytest.mark.unit
def test_fetch_room_data_dumps_fixture_when_enabled(monkeypatch):
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": {
                "data": {
                    "title": "Test Room"
                }
            }
        },
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": {
                "data": [
                    {
                        "title": "Task 1",
                        "description": "Desc",
                        "questions": []
                    }
                ]
            }
        }
    ]

    def mock_collect_responses(url, headless):
        _ = url, headless
        return responses

    monkeypatch.setattr(
        "thm2org.extractor.collect_responses",
        mock_collect_responses
    )

    dumped = []

    def mock_dump(raw):
        dumped.append(raw)

    monkeypatch.setattr(
        "thm2org.extractor.dump_room_fixture",
        mock_dump
    )

    result = fetch_room_data(
        "https://tryhackme.com/room/test",
        headless=True,
        save_fixtures=True,
    )

    assert len(dumped) == 1
    assert dumped[0] == result
