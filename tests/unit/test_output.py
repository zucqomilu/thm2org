import pytest
from pathlib import Path
from thm2org.core import write_output, generate_filename
from unittest.mock import patch


@pytest.mark.unit
def test_write_output_creates_file(tmp_path):
    file_path = tmp_path / "test.org"
    content = "Hello Org"

    write_output(file_path, content)

    assert file_path.exists()
    assert file_path.read_text() == "Hello Org"

    
@pytest.mark.unit
def test_write_output_overwrites_file(tmp_path):
    file_path = tmp_path / "test.org"

    file_path.write_text("Old content")

    write_output(file_path, "New content")

    assert file_path.read_text() == "New content"


@pytest.mark.unit
def test_write_output_invalid_path():
    with pytest.raises(Exception):
        write_output(Path("/invalid/path/test.org"), "content")


@pytest.mark.unit
def test_write_output_creates_directories(tmp_path):
    file_path = tmp_path / "nested" / "dir" / "test.org"

    write_output(file_path, "content")

    assert file_path.exists()


@pytest.mark.unit
def test_write_output_returns_path(tmp_path):
    file_path = tmp_path / "test.org"

    result = write_output(file_path, "content")

    assert result == str(file_path)


@pytest.mark.unit
@patch("thm2org.output.logger")
def test_write_output_logs_start(mock_logger, tmp_path):
    path = tmp_path / "test.org"

    write_output(path, "hello")

    mock_logger.info.assert_any_call(
        "Writing output file: %s",
        path
    )


@pytest.mark.unit
@patch("thm2org.output.logger")
def test_write_output_logs_success(mock_logger, tmp_path):
    path = tmp_path / "test.org"

    write_output(path, "hello")

    mock_logger.info.assert_any_call(
        "Successfully wrote output file: %s",
        path
    )


@pytest.mark.unit
@patch("thm2org.output.logger")
def test_generate_filename_logs_result(mock_logger):
    result = generate_filename("Test Room")

    assert result == "test_room.org"

    mock_logger.info.assert_called_once_with(
        "Generated filename '%s' from room '%s'",
        "test_room.org",
        "Test Room"
    )


@pytest.mark.unit
@patch("thm2org.output.logger")
@patch("builtins.open")
def test_write_output_logs_failure(mock_open, mock_logger):
    mock_open.side_effect = OSError("disk full")

    with pytest.raises(OSError):
        write_output(Path("test.org"), "hello")

    mock_logger.error.assert_called_once()
