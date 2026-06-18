import pytest
from typer.testing import CliRunner
from thm2org.cli import app


runner = CliRunner()


@pytest.mark.integration
def test_run_invalid_url():
    result = runner.invoke(app, ["run", "not-a-url"])

    assert result.exit_code == 1
    assert "Invalid URL" in result.stdout


@pytest.mark.integration
def test_run_calls_process_room(monkeypatch):
    captured = {}

    def mock_process_room(url, output, headless, debug):
        captured["url"] = url
        captured["output"] = output
        captured["headless"] = headless
        captured["debug"] = debug

    monkeypatch.setattr(
        "thm2org.cli.process_room",
        mock_process_room,
    )

    result = runner.invoke(
        app,
        [
            "run",
            "https://tryhackme.com/room/test",
            "--output",
            "notes",
            "--headless",
            "--debug",
        ],
    )

    assert result.exit_code == 0

    assert captured == {
        "url": "https://tryhackme.com/room/test",
        "output": "notes",
        "headless": True,
        "debug": True,
    }


@pytest.mark.integration
def test_run_session_expired(monkeypatch):
    def mock_process_room(url, output, headless, debug):
        _ = url, output, headless, debug
        raise RuntimeError("Session expired")

    monkeypatch.setattr(
        "thm2org.cli.process_room",
        mock_process_room,
    )

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1
    assert "Authentication failed. Run `thm2org login` to re-authenticate." in result.stdout
    

@pytest.mark.integration
def test_run_runtime_error(monkeypatch):
    def mock_process_room(url, output, headless, debug):
        _ = url, output, headless, debug
        raise RuntimeError("Something broke")

    monkeypatch.setattr(
        "thm2org.cli.process_room",
        mock_process_room,
    )

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1
    assert "Error: Something broke" in result.stdout


@pytest.mark.integration
def test_run_generic_exception(monkeypatch):
    def mock_process_room(url, output, headless, debug):
        _ = url, output, headless, debug
        raise ValueError("Boom")

    monkeypatch.setattr(
        "thm2org.cli.process_room",
        mock_process_room,
    )

    result = runner.invoke(app, ["run", "https://tryhackme.com/room/test"])

    assert result.exit_code == 1
    assert "Error: Boom" in result.stdout


@pytest.mark.integration
def test_login_command(monkeypatch):
    called = False

    def mock_save_login_state():
        nonlocal called
        called = True

    monkeypatch.setattr(
        "thm2org.cli.save_login_state",
        mock_save_login_state,
    )

    result = runner.invoke(app, ["login"])

    assert result.exit_code == 0
    assert called
    assert "Session refreshed" in result.stdout


@pytest.mark.integration
def test_run_command_creates_output_file(
    tmp_path,
    load_fixture,
    monkeypatch,
):
    raw = load_fixture("parser/room_packetsframes.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    def mock_process_room_images(parsed, assets_dir):
        _ = parsed, assets_dir
        return None

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images,
    )

    result = runner.invoke(
        app,
        [
            "run",
            "https://tryhackme.com/room/test",
            "--output",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 0

    output_file = (
        tmp_path
        / "packets_frames"
        / "packets_frames.org"
    )

    assert output_file.exists()

    content = output_file.read_text()

    assert "#+TITLE: Packets Frames" in content


@pytest.mark.integration
def test_login_command_calls_save_login_state(monkeypatch):
    called = False

    def mock_save_login_state():
        nonlocal called
        called = True

    monkeypatch.setattr(
        "thm2org.cli.save_login_state",
        mock_save_login_state,
    )

    result = runner.invoke(app, ["login"])

    assert result.exit_code == 0
    assert called is True
    assert "Session refreshed" in result.stdout


@pytest.mark.integration
def test_login_command_failure(monkeypatch):
    def mock_save_login_state():
        raise RuntimeError("Browser failed")

    monkeypatch.setattr(
        "thm2org.cli.save_login_state",
        mock_save_login_state,
    )

    result = runner.invoke(app, ["login"])

    assert result.exit_code == 1
    assert "Browser failed" in result.stdout
