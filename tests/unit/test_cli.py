import pytest
from unittest.mock import patch
from typer.testing import CliRunner
from thm2org.cli import app


runner = CliRunner()


@pytest.mark.unit
def test_cli_accepts_valid_url():
    result = runner.invoke(app, ["https://tryhackme.com/room/testroom"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_rejects_invalid_url():
    result = runner.invoke(app, ["invalid-url"])
    
    assert result.exit_code != 0
    assert "Invalid URL" in result.output


@pytest.mark.unit
def test_cli_output_argument():
    result = runner.invoke(app, ["https://tryhackme.com/room/testroom", "--output", "file.org"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_format_argument():
    result = runner.invoke(app, ["https://tryhackme.com/room/testroom", "--format", "file.org"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_headless_argument():
    result = runner.invoke(app, ["https://tryhackme.com/room/testroom", "--headless"])

    assert result.exit_code == 0


@pytest.mark.unit
def test_cli_calls_main_logic():
    with patch("thm2org.cli.process_room") as mock_process:
        result = runner.invoke(app, ["https://tryhackme.com/room/testroom"])

        assert result.exit_code == 0
        mock_process.assert_called_once()


@pytest.mark.unit
def test_cli_calls_process_room_with_correct_args():
    with patch("thm2org.cli.process_room") as mock_process:
        result = runner.invoke(
            app,
            [
                "https://tryhackme.com/room/testroom",
                "--output", "file.org",
                "--format", "org",
                "--headless"
            ]
        )

        assert result.exit_code == 0

        mock_process.assert_called_once_with(
            "https://tryhackme.com/room/testroom",
            "file.org",
            "org",
            True
        )        


@pytest.mark.unit
def test_cli_handles_exception():
    with patch("thm2org.cli.process_room", side_effect=Exception("Boom")):
        result = runner.invoke(app,["https://tryhackme.com/room/testroom"])

        assert result.exit_code != 0
        assert "Error" in result.output


@pytest.mark.unit
def test_cli_default_values():
    from unittest.mock import patch

    with patch("thm2org.cli.process_room") as mock_process:
        result = runner.invoke(app,["https://tryhackme.com/room/testroom"])

        assert result.exit_code == 0

        mock_process.assert_called_once_with(
            "https://tryhackme.com/room/testroom",
            None,     # output
            "org",    # format
            False     # headless
        )


@pytest.mark.unit
def test_cli_help():
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Usage" in result.output
