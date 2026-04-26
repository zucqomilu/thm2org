import pytest
from thm2org.auth import is_session_valid
from unit.test_extractor import make_response, make_bad_response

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
