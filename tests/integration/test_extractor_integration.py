import pytest
from thm2org.extractor import extract_room_details, extract_room_tasks, fetch_room_data, extract_room


@pytest.mark.integration
def test_extract_room_details(load_fixture):
    details = load_fixture("extractor/room_details_response.json")

    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": details
        }
    ]

    result = extract_room_details(responses)

    assert result["room_name"] == "Packets & Frames"
    assert result["difficulty"] == "easy"
    assert result["topic"] == "walkthrough"
    assert result["code"] == "packetsframes"


@pytest.mark.integration
def test_extract_room_tasks(load_fixture):
    raw = load_fixture("parser/room_packetsframes.json")

    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": raw["tasks"],
        }
    ]

    result = extract_room_tasks(responses)

    assert "data" in result
    assert len(result["data"]) == 1
    assert result["data"][0]["title"] == "What are Packets and Frames"


@pytest.mark.integration
def test_fetch_room_data_success(load_fixture, monkeypatch):
    details = load_fixture("extractor/room_details_response.json")
    tasks = load_fixture("extractor/room_tasks_response.json")

    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 200,
            "data": details
        },
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": tasks["tasks"]
        },
    ]

    def mock_collect_responses(url, headless, save_fixtures):
        _ = url, headless, save_fixtures
        return responses

    monkeypatch.setattr(
        "thm2org.extractor.collect_responses",
        mock_collect_responses,
    )

    result = fetch_room_data(
        "https://tryhackme.com/room/test",
        headless=True,
        save_fixtures=False
    )

    assert result["room_name"] == "Packets & Frames"
    assert "tasks" in result
    assert "details" in result


@pytest.mark.integration
def test_fetch_room_data_session_expired(monkeypatch):
    def mock_collect_responses(url, headless, save_fixtures):
        _ = url, headless, save_fixtures
        return []

    monkeypatch.setattr(
        "thm2org.extractor.collect_responses",
        mock_collect_responses,
    )

    with pytest.raises(RuntimeError, match="Session expired"):
        fetch_room_data(
            "https://tryhackme.com/room/test",
            headless=True,
            save_fixtures=False
        )


@pytest.mark.integration
def test_extract_room_invalid_url():
    with pytest.raises(ValueError, match="Invalid URL"):
        extract_room("not-a-url", headless=True)


@pytest.mark.integration
def test_extract_room_calls_fetch(monkeypatch):
    expected = {"room_name": "test"}

    def mock_fetch_room_data(url, headless, save_fixtures):
        _ = url, headless, save_fixtures
        return expected

    monkeypatch.setattr(
        "thm2org.extractor.fetch_room_data",
        mock_fetch_room_data,
    )

    result = extract_room(
        "https://tryhackme.com/room/test",
        headless=True,
        save_fixtures=False
    )

    assert result == expected


@pytest.mark.integration
def test_extract_room_details_invalid_response():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/details",
            "status": 500,
            "data": {},
        }
    ]

    result = extract_room_details(responses)

    assert result == {}


@pytest.mark.integration
def test_extract_room_tasks_invalid_data():
    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": {"invalid": "shape"},
        }
    ]

    result = extract_room_tasks(responses)

    assert result == {}


@pytest.mark.integration
def test_fetch_room_data_without_details(load_fixture, monkeypatch):
    tasks = load_fixture("extractor/room_tasks_response.json")

    responses = [
        {
            "url": "https://tryhackme.com/api/v2/rooms/tasks",
            "status": 200,
            "data": tasks["tasks"],
        }
    ]

    def mock_fetch_room_data(url, headless, save_fixtures):
        _ = url, headless, save_fixtures
        return responses

    monkeypatch.setattr(
        "thm2org.extractor.collect_responses",
        mock_fetch_room_data
    )

    result = fetch_room_data(
        "https://tryhackme.com/room/test",
        headless=True,
        save_fixtures=False
    )

    assert result["room_name"] == ""
