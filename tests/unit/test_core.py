import pytest
from thm2org.core import process_room
from unittest.mock import patch


@pytest.mark.unit
def test_process_room_calls_extractor():
    with patch("thm2org.core.extract_room") as mock_extract:
        with patch("thm2org.core.format_output"):
            with patch("thm2org.core.write_output"):
                process_room("url", None, "org", False)

                mock_extract.assert_called_once_with("url", False)


@pytest.mark.unit
def test_process_room_passes_data_to_formatter():
    with patch("thm2org.core.extract_room") as mock_extract:
        with patch("thm2org.core.format_output") as mock_format:
            with patch("thm2org.core.write_output"):

                mock_extract.return_value = {"room_name": "test", "tasks": []}

                process_room("url", None, "org", False)

                mock_format.assert_called_once_with(
                    {"room_name": "test", "tasks": []},
                    "org"
                )


@pytest.mark.unit
def test_process_room_uses_formatter_output():
    with patch("thm2org.core.extract_room") as mock_extract:
        with patch("thm2org.core.format_output") as mock_format:
            with patch("thm2org.core.write_output") as mock_write:

                mock_extract.return_value = {"room_name": "test", "tasks": []}
                mock_format.return_value = "formatted content"
                mock_write.return_value = "test.org"

                result = process_room("url", None, "org", False)

                assert result == "test.org"

                mock_write.assert_called_once_with(
                    "test.org",
                    "formatted content"
                )


@pytest.mark.unit
def test_process_room_writes_file():
    with patch("thm2org.core.extract_room") as mock_extract:
        with patch("thm2org.core.format_output") as mock_format:
            with patch("thm2org.core.write_output") as mock_write:

                mock_extract.return_value = {"room_name": "test", "tasks": []}
                mock_format.return_value = "formatted content"

                process_room("url", "file.org", "org", False)

                mock_write.assert_called_once_with(
                    "file.org",
                    "formatted content"
                )


@pytest.mark.unit
def test_process_room_generates_filename_if_missing():
    with patch("thm2org.core.extract_room") as mock_extract:
        with patch("thm2org.core.format_output") as mock_format:
            with patch("thm2org.core.write_output") as mock_write:

                mock_extract.return_value = {"room_name": "test-room", "tasks": []}
                mock_format.return_value = "formatted content"

                process_room("url", None, "org", False)

                mock_write.assert_called_once()


@pytest.mark.unit
def test_process_room_raises_if_no_data():
    from unittest.mock import patch

    with patch("thm2org.core.extract_room") as mock_extract:
        mock_extract.return_value = None

        try:
            process_room("url", None, "org", False)
        except ValueError as e:
            assert "no data" in str(e).lower()
        else:
            assert False, "Expected ValueError"
