import pytest
from unittest.mock import patch
from typer.testing import CliRunner
from thm2org.cli import app


runner = CliRunner()


@pytest.fixture
def mock_process():
    with patch("thm2org.cli.process_room") as mock:
        yield mock


@pytest.mark.unit
def test_cli_accepts_valid_url(mock_process):
    assert mock_process is not None
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_rejects_invalid_url():
    result = runner.invoke(app, ["run", "invalid-url"])
    
    assert result.exit_code != 0
    assert "Invalid URL" in result.output


@pytest.mark.unit
def test_cli_output_argument(mock_process):
    assert mock_process is not None
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom", "--output", "file.org"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_headless_argument(mock_process):
    assert mock_process is not None
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom", "--headless"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_calls_main_logic(mock_process):
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom"])

    assert result.exit_code == 0
    mock_process.assert_called_once()


@pytest.mark.unit
def test_cli_calls_process_room_with_correct_args(mock_process):
    result = runner.invoke(
        app,
        [
            "run",
            "https://tryhackme.com/room/testroom",
            "--output", "file.org",
            "--headless"
        ]
    )

    assert result.exit_code == 0

    mock_process.assert_called_once_with(
        "https://tryhackme.com/room/testroom",
        "file.org",
        True,
        False
    )        


@pytest.mark.unit
def test_cli_handles_exception():
    with patch("thm2org.cli.process_room", side_effect=Exception("Boom")):
        result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom"])

        assert result.exit_code != 0
        assert "Error: Boom" in result.output


@pytest.mark.unit
def test_cli_default_values(mock_process):
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom"])

    assert result.exit_code == 0

    mock_process.assert_called_once_with(
        "https://tryhackme.com/room/testroom",
        None,      # output
        False,     # headless
        False      # debug default
    )

        
@pytest.mark.unit
def test_cli_debug_flag(mock_process):
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom", "--debug"])

    assert result.exit_code == 0

    mock_process.assert_called_once_with(
        "https://tryhackme.com/room/testroom",
        None,
        False,
        True  # ✅ debug enabled
    )


@pytest.mark.unit
def test_cli_help():
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Usage" in result.output


@pytest.mark.unit
def test_cli_shows_auth_error():
    with patch("thm2org.cli.process_room", side_effect=RuntimeError("Session expired or invalid")):
        result = runner.invoke(app, ["run", "https://tryhackme.com/room/testroom"])

        assert result.exit_code != 0
        assert "Authentication failed" in result.output


@pytest.mark.unit
def test_cli_refresh_command_calls_login():
    with patch("thm2org.cli.save_login_state") as mock_save:
        result = runner.invoke(app, ["login"])

        assert result.exit_code == 0
        mock_save.assert_called_once()


@pytest.mark.unit
def test_cli_refresh_outputs_message():
    with patch("thm2org.cli.save_login_state"):
        result = runner.invoke(app, ["login"])

        assert "Session refreshed" in result.output


@pytest.mark.unit
def test_cli_login_help():
    result = runner.invoke(app, ["login", "--help"])

    assert result.exit_code == 0
    assert "Log in to TryHackMe" in result.output


@pytest.mark.unit
@patch("thm2org.cli.process_room")
def test_run_handles_generic_exception(mock_process):
    mock_process.side_effect = Exception("boom")

    result = runner.invoke(
        app,
        ["run", "https://tryhackme.com/room/test"]
    )

    assert result.exit_code == 1
    assert "Error: boom" in result.output


@pytest.mark.unit
@patch("thm2org.cli.process_room")
def test_run_handles_runtime_error(mock_process):
    mock_process.side_effect = RuntimeError("Something failed")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1
    assert "Error: Something failed" in result.output


@pytest.mark.unit
@patch("thm2org.cli.process_room")
def test_cli_authentication_failure(mock_process):
    mock_process.side_effect = RuntimeError("Session expired")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1

    assert "Authentication failed" in result.output
    

@pytest.mark.unit
@patch("thm2org.cli.process_room")
def test_cli_handles_unknown_error(mock_process):
    mock_process.side_effect = Exception("boom")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1
    assert "Error: boom" in result.output


@pytest.mark.unit
@patch("thm2org.cli.logger")
@patch("thm2org.cli.process_room")
def test_run_logs_start(_, mock_logger):
    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 0

    mock_logger.info.assert_any_call(
        "Processing room url=%s output=%s headless=%s debug=%s",
        "https://tryhackme.com/room/test",
        None,
        False,
        False,
    )


@pytest.mark.unit
@patch("thm2org.cli.logger")
@patch("thm2org.cli.process_room")
def test_run_logs_auth_failure(mock_process, mock_logger):
    mock_process.side_effect = RuntimeError("Session expired")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1

    mock_logger.error.assert_called_once_with(
        "Authentication failed: session expired"
    )


@pytest.mark.unit
@patch("thm2org.cli.logger")
@patch("thm2org.cli.process_room")
def test_run_logs_generic_runtime_error(mock_process, mock_logger):
    mock_process.side_effect = RuntimeError("Something failed")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1

    mock_logger.error.assert_called_once_with(
        "Runtime error: %s",
        "Something failed"
    )


@pytest.mark.unit
@patch("thm2org.cli.logger")
@patch("thm2org.cli.process_room")
def test_run_logs_unexpected_exception(mock_process, mock_logger):
    mock_process.side_effect = Exception("boom")

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1

    mock_logger.exception.assert_called_once()


@pytest.mark.unit
@patch("thm2org.cli.logger")
@patch("thm2org.cli.save_login_state")
def test_login_logs_refresh(_, mock_logger):
    result = runner.invoke(app, ["login"])

    assert result.exit_code == 0

    mock_logger.info.assert_any_call(
        "Starting login flow"
    )

    mock_logger.info.assert_any_call(
        "Session refreshed"
    )


@pytest.mark.unit
@patch("thm2org.cli.publish")
def test_medium_cli(mock_publish):
    result = runner.invoke(app, ["medium", "article.md"])

    assert result.exit_code == 0
    mock_publish.assert_called_once_with("article.md")
