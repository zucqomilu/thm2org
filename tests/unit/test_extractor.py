import pytest
from thm2org.extractor import extract_room, fetch_room_data, extract_room_tasks, is_valid_url
from unittest.mock import patch
from types import SimpleNamespace


@pytest.fixture
def mock_collect():
    with patch("thm2org.extractor.collect_responses") as mock:
        yield mock


def make_response(data, status=200, url="https://tryhackme.com/api/v2/rooms/tasks"):
    return SimpleNamespace(
        url=url,
        status=status,
        json=lambda: data
    )


def make_bad_response():
    def bad_json():
        raise Exception("bad json")
    
    return SimpleNamespace(
        url="https://tryhackme.com/api/v2/rooms/tasks",
        status=200,
        json=bad_json
    )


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
    result = extract_room_tasks([make_response({"data": ["task1"]})])

    assert result == {"data": ["task1"]}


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
    calls = []

    def make_json(data):
        def fn():
            calls.append(data)
            return data
        return fn

    responses = [
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=make_json({"data": ["first"]})
        ),
        SimpleNamespace(
            url="https://tryhackme.com/api/v2/rooms/tasks",
            status=200,
            json=make_json({"data": ["second"]})
        ),
    ]

    result = extract_room_tasks(responses)

    assert result == {"data": ["first"]}
    assert calls == [{"data": ["first"]}]  # second never called


@pytest.mark.unit
def test_extract_room_tasks_returns_first_valid_match():
    responses = [
        make_response({"data": ["first"]}),
        make_response({"data": ["second"]})
    ]

    result = extract_room_tasks(responses)

    assert result == {"data": ["first"]}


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
        
    assert "data" in result
    assert isinstance(result["data"], list)


@pytest.mark.unit
def test_extract_room_tasks_is_list(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]
            
    result = extract_room("https://tryhackme.com/room/test", True)
        
    assert isinstance(result["data"], list)


@pytest.mark.unit
def test_extract_room_task_structure_empty(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]

    result = extract_room("https://tryhackme.com/room/test", True)
    
    assert result["data"] == []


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

    task = result["data"][0]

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

    question = result["data"][0]["questions"][0]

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
    extract_room("https://tryhackme.com/room/test", False)

    mock_collect.assert_called_once_with(
        "https://tryhackme.com/room/test",
        False
    )

    
@pytest.mark.unit
def test_extract_room_returns_raw_data(mock_collect):
    mock_collect.return_value = [make_response({"data": []})]

    result = extract_room("https://tryhackme.com/room/test", True)

    assert result == {"data": []}
        

@pytest.mark.unit
def test_fetch_room_data_extracts_api_response(mock_collect):
    mock_collect.return_value = [make_response({"data": ["task1"]})]

    result = fetch_room_data("https://tryhackme.com/room/test", True)

    assert result == {"data": ["task1"]}


@pytest.mark.unit
def test_fetch_room_data_returns_empty_if_no_match(mock_collect):
    mock_collect.return_value = []

    result = fetch_room_data("https://tryhackme.com/room/test", True)

    assert result == {}
        

@pytest.mark.unit
def test_fetch_room_data_handles_invalid_json(mock_collect):
    mock_collect.return_value = [make_bad_response()]

    result = fetch_room_data("https://tryhackme.com/room/test", True)

    assert result == {}
