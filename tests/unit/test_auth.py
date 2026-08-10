import pytest
from thm2org.auth import is_session_valid, is_valid_room_data
from unit.test_extractor import make_response, make_bad_response
from unittest.mock import patch, MagicMock
from thm2org.auth import save_login_state


@pytest.mark.unit
def test_session_valid_when_api_returns_200():
    responses = [
        make_response({"data": []}, status=200)
    ]

    assert is_session_valid(responses) is True


@pytest.mark.unit
def test_session_invalid_on_401():
    responses = [
        make_response({}, status=401)
    ]

    assert is_session_valid(responses) is False


@pytest.mark.unit
def test_session_invalid_on_403():
    responses = [
        make_response({}, status=403)
    ]

    assert is_session_valid(responses) is False


@pytest.mark.unit
def test_session_invalid_when_no_valid_api_response():
    responses = [
        make_response({}, url="https://tryhackme.com/other", status=200)
    ]

    assert is_session_valid(responses) is False


@pytest.mark.unit
def test_session_invalid_on_empty_responses():
    assert is_session_valid([]) is False


@pytest.mark.unit
def test_session_invalid_on_200_but_bad_json():
    responses = [
        make_bad_response()
    ]

    assert is_session_valid(responses) is False


@pytest.mark.unit
def test_room_data_invalid_when_data_not_list():
    data = {"data": "bad"}

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_task_not_dict():
    data = {
        "data": ["bad"]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_title_not_string():
    data = {
        "data": [
            {
                "title": 123,
                "description": "",
                "questions": []
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_description_not_string():
    data = {
        "data": [
            {
                "title": "Task",
                "description": 123,
                "questions": []
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_questions_not_list():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": "bad"
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_question_not_dict():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": ["bad"]
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_question_not_string():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": [
                    {
                        "question": 123
                    }
                ]
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_hint_invalid():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": [
                    {
                        "question": "Q1",
                        "hint": 123
                    }
                ]
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_progress_not_dict():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": [
                    {
                        "question": "Q1",
                        "progress": "bad"
                    }
                ]
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
def test_room_data_invalid_when_submission_not_string():
    data = {
        "data": [
            {
                "title": "Task",
                "description": "",
                "questions": [
                    {
                        "question": "Q1",
                        "progress": {
                            "submission": 123
                        }
                    }
                ]
            }
        ]
    }

    assert is_valid_room_data(data) is False


@pytest.mark.unit
@patch("builtins.input", return_value="")
@patch("thm2org.auth.sync_playwright")
def test_save_login_state(mock_playwright, _, tmp_path):
    mock_page = MagicMock()
    mock_context = MagicMock()
    mock_browser = MagicMock()

    mock_context.new_page.return_value = mock_page
    mock_browser.new_context.return_value = mock_context

    mock_p = MagicMock()
    mock_p.chromium.launch.return_value = mock_browser

    mock_playwright.return_value.__enter__.return_value = mock_p

    storage_path = tmp_path / "test.json"

    save_login_state(path=storage_path)

    mock_p.chromium.launch.assert_called_once_with(channel='chrome', headless=False)
    mock_page.goto.assert_called_once_with(
        "https://tryhackme.com/login"
    )

    mock_context.storage_state.assert_called_once_with(
        path=storage_path
    )

    mock_browser.close.assert_called_once()


@pytest.mark.unit
def test_session_logs_warning_on_401(caplog):
    responses = [
        make_response({}, status=401)
    ]

    with caplog.at_level("WARNING"):
        assert is_session_valid(responses) is False

    assert "Session invalid" in caplog.text


@pytest.mark.unit
def test_session_logs_success(caplog):
    responses = [
        make_response({"data": []}, status=200)
    ]

    with caplog.at_level("INFO"):
        assert is_session_valid(responses) is True

    assert "Session validation successful" in caplog.text


@pytest.mark.unit
def test_session_logs_no_valid_response(caplog):
    responses = []

    with caplog.at_level("WARNING"):
        assert is_session_valid(responses) is False

    assert "No valid room task response found" in caplog.text


@pytest.mark.unit
@patch("thm2org.auth.sync_playwright")
def test_save_login_state_logs_exception(mock_playwright, caplog):
    mock_playwright.side_effect = RuntimeError("boom")

    with caplog.at_level("ERROR"):
        with pytest.raises(RuntimeError):
            save_login_state()

    assert "Failed to save login state" in caplog.text
