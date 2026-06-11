import pytest
from thm2org.core import process_room
from unittest.mock import patch
from pathlib import Path


@pytest.fixture
def core_mocks():
    with patch("thm2org.core.extract_room") as extract, \
         patch("thm2org.core.parse_api") as parse, \
         patch("thm2org.core.process_room_images") as images, \
         patch("thm2org.core.format_output") as fmt, \
         patch("thm2org.core.write_output") as write, \
         patch("thm2org.core.dump_json") as dump, \
         patch("thm2org.core.Path.mkdir"):

        yield extract, parse, images, fmt, write, dump


@pytest.mark.unit
def test_process_room_calls_extractor(core_mocks):
    mock_extract, mock_parse, _, _, _, _ = core_mocks

    mock_parse.return_value = {
        "room_name": "Test Room",
        "tasks": []
    }
    
    process_room("url", "", False)

    mock_extract.assert_called_once_with("url", False)


@pytest.mark.unit
def test_process_room_passes_data_to_formatter(core_mocks):
    mock_extract, mock_parse, _, mock_format, _, _ = core_mocks

    raw = {"data": []}
    parsed = {"room_name": "test", "tasks": []}

    mock_extract.return_value = raw
    mock_parse.return_value = parsed

    process_room("url", "", False)

    mock_format.assert_called_once_with(parsed)


@pytest.mark.unit
def test_process_room_uses_formatter_output(core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "formatted content"
    mock_write.return_value = "test.org"

    result = process_room("url", "", False)

    assert result == "test.org"

    mock_write.assert_called_once_with(
        Path("test/test.org"),
        "formatted content"
    )


@pytest.mark.unit
def test_process_room_writes_file(core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "formatted content"

    process_room("url", "file.org", False)

    mock_write.assert_called_once_with(
        Path("file.org"),
        "formatted content"
    )


@pytest.mark.unit
def test_process_room_generates_filename_if_missing(core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test-room", "tasks": []}
    mock_format.return_value = "formatted content"

    process_room("url", "", False)

    mock_write.assert_called_once()


@pytest.mark.unit
def test_process_room_raises_if_no_data(core_mocks):
    mock_extract, _, _, _, _, _ = core_mocks
    mock_extract.return_value = None

    try:
        process_room("url", "", False)
    except ValueError as e:
        assert "no data" in str(e).lower()
    else:
        assert False, "Expected ValueError"

            
@pytest.mark.unit
def test_process_room_debug_dumps_file(core_mocks):
    mock_extract, mock_parse, _, mock_format, _, mock_dump = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "output"

    process_room("url", "", True, debug=True)

    mock_dump.assert_called_once_with({"data": []}, "debug_raw.json")


@pytest.mark.unit
def test_process_room_output_directory(core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "How Websites Work", "tasks": []}
    mock_format.return_value = "formatted content"

    process_room("url", "/tmp/output", False)

    mock_write.assert_called_once_with(
        Path("/tmp/output/how_websites_work/how_websites_work.org"),
        "formatted content"
    )


@pytest.mark.unit
@patch("thm2org.core.logger")
def test_process_room_logs_start(mock_logger, core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "content"
    mock_write.return_value = "test/test.org"

    process_room("https://tryhackme.com/room/test", "", False)

    mock_logger.info.assert_any_call(
        "Starting room processing url=%s output=%s headless=%s debug=%s",
        "https://tryhackme.com/room/test",
        "",
        False,
        False,
    )


@pytest.mark.unit
@patch("thm2org.core.logger")
def test_process_room_logs_extractor_failure(mock_logger, core_mocks):
    mock_extract, _, _, _, _, _ = core_mocks
    mock_extract.return_value = None

    with pytest.raises(ValueError):
        process_room("url", "", False)

    mock_logger.error.assert_called_once_with(
        "Extractor returned no data for url=%s",
        "url"
    )


@pytest.mark.unit
@patch("thm2org.core.logger")
def test_process_room_logs_debug_dump(mock_logger, core_mocks):
    mock_extract, mock_parse, _, mock_format, _, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "output"

    process_room("url", "", False, debug=True)

    mock_logger.debug.assert_any_call(
        "Writing debug dump to debug_raw.json"
    )


@pytest.mark.unit
@patch("thm2org.core.logger")
def test_process_room_logs_output_directory(mock_logger, core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {
        "room_name": "How Websites Work",
        "tasks": []
    }
    mock_format.return_value = "formatted content"
    mock_write.return_value = "ok"

    process_room("url", "/tmp/output", False)

    mock_logger.info.assert_any_call(
        "Using output directory: %s",
        Path("/tmp/output")
    )


@pytest.mark.unit
@patch("thm2org.core.logger")
def test_process_room_logs_success(mock_logger, core_mocks):
    mock_extract, mock_parse, _, mock_format, mock_write, _ = core_mocks

    mock_extract.return_value = {"data": []}
    mock_parse.return_value = {"room_name": "test", "tasks": []}
    mock_format.return_value = "content"
    mock_write.return_value = "test/test.org"

    process_room("url", "", False)

    mock_logger.info.assert_any_call(
        "Room processed successfully: %s",
        "test/test.org"
    )
