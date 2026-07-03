import pytest
import requests
from thm2org.media import download_and_process_image, process_room_images, download_task_images, convert_svg_to_png
from unittest.mock import patch, MagicMock
from thm2org.types import RoomDict


@pytest.mark.unit
def test_download_image_empty_url(tmp_path):
    result = download_and_process_image("", tmp_path / "test.png")
    assert result == ""


@pytest.mark.unit
def test_download_image_already_exists(tmp_path):
    output = tmp_path / "image.png"
    output.touch()  # create file

    result = download_and_process_image(
        "http://example.com/image.png",
        output
    )

    assert result.endswith(".png")


@pytest.mark.unit
@patch("thm2org.media.requests.get")
@patch("thm2org.media.Image.open")
def test_download_image_png(mock_open, mock_get, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"fakeimage"
    mock_response.headers = {"Content-Type": "image/png"}
    mock_response.raise_for_status = MagicMock()

    mock_get.return_value = mock_response

    mock_img = MagicMock()
    mock_converted = MagicMock()
    
    mock_open.return_value = mock_img
    mock_img.convert.return_value = mock_converted

    output = tmp_path / "img.png"

    result = download_and_process_image(
        "http://example.com/image.png",
        output
    )

    mock_get.assert_called_once()
    mock_open.assert_called_once()
    mock_converted.save.assert_called_once()

    assert result.endswith(".png")


@pytest.mark.unit
@patch("thm2org.media.convert_svg_to_png")
@patch("thm2org.media.Image.open")
@patch("thm2org.media.requests.get")
def test_download_image_svg(mock_get, mock_open, mock_svg, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"<svg></svg>"
    mock_response.headers = {"Content-Type": "image/svg+xml"}
    mock_response.raise_for_status = MagicMock()

    mock_get.return_value = mock_response
    mock_svg.return_value = b"fake-png-data"

    mock_img = MagicMock()
    mock_converted = MagicMock()
    
    mock_open.return_value = mock_img
    mock_img.convert.return_value = mock_converted

    output = tmp_path / "img.svg"

    result = download_and_process_image(
        "http://example.com/image.svg",
        output
    )

    mock_svg.assert_called_once()
    mock_open.assert_called_once()
    mock_converted.save.assert_called_once()

    assert result.endswith(".png")


@pytest.mark.unit
@patch("thm2org.media.requests.get")
@patch("thm2org.media.Image.open")
def test_resize_applied(mock_open, mock_get, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"img"
    mock_response.headers = {"Content-Type": "image/png"}
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    mock_img = MagicMock()
    mock_converted = MagicMock()
    mock_resized = MagicMock()
    
    mock_open.return_value = mock_img
    mock_img.convert.return_value = mock_converted
    mock_converted.resize.return_value = mock_resized

    output = tmp_path / "img.png"

    download_and_process_image(
        "http://example.com/image.png",
        output,
        resize=(100, 100),
    )

    mock_converted.resize.assert_called_once()
    mock_resized.save.assert_called_once()


@pytest.mark.unit
@patch("thm2org.media.requests.get")
@patch("thm2org.media.Image.open")
def test_max_width_applied(mock_open, mock_get, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"img"
    mock_response.headers = {"Content-Type": "image/png"}
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    mock_img = MagicMock()
    mock_converted = MagicMock()
    mock_resized = MagicMock()

    mock_open.return_value = mock_img
    mock_img.convert.return_value = mock_converted

    mock_converted.size = (2000, 1000)
    mock_converted.resize.return_value = mock_resized

    output = tmp_path / "img.png"

    download_and_process_image(
        "http://example.com/image.png",
        output,
        max_width=1000,
    )

    mock_converted.resize.assert_called_once()
    mock_resized.save.assert_called_once()


@pytest.mark.unit
@patch("thm2org.media.download_and_process_image")
def test_process_room_images(mock_download, tmp_path):
    mock_download.side_effect = ["icon.png", "hero.png"]

    room: RoomDict = {
        "room_name": "",
        "tasks": [],
        "path": None,
        "topic": "",
        "difficulty": "",
        "summary": "",
        "code": "",
        "icon": "icon_url",
        "hero_image": "hero_url"
    }

    result = process_room_images(room, tmp_path)

    assert result == {
        "icon": "icon.png",
        "hero_image": "hero.png"
    }

    assert mock_download.call_count == 2


@pytest.mark.unit
@patch("thm2org.media.download_and_process_image")
def test_process_room_images_missing_icon(
    mock_download,
    tmp_path
):
    mock_download.return_value = "hero.png"

    room: RoomDict = {
        "room_name": "",
        "tasks": [],
        "path": None,
        "topic": "",
        "difficulty": "",
        "summary": "",
        "code": "",
        "icon": None,
        "hero_image": "hero_url"
    }

    result = process_room_images(room, tmp_path)

    assert result["icon"] == ""
    assert result["hero_image"] == "hero.png"

    mock_download.assert_called_once()


@pytest.mark.unit
@patch("thm2org.media.download_and_process_image")
def test_process_room_images_missing_hero(
    mock_download,
    tmp_path
):
    mock_download.return_value = "icon.png"

    room: RoomDict = {
        "room_name": "",
        "tasks": [],
        "path": None,
        "topic": "",
        "difficulty": "",
        "summary": "",
        "code": "",
        "icon": "icon_url",
        "hero_image": None
    }

    result = process_room_images(room, tmp_path)

    assert result["icon"] == "icon.png"
    assert result["hero_image"] == ""

    mock_download.assert_called_once()


@pytest.mark.unit
@patch("thm2org.media.requests.get")
def test_download_image_handles_timeout(mock_get, tmp_path):
    mock_get.side_effect = requests.Timeout

    result = download_and_process_image(
        "http://example.com/test.png",
        tmp_path / "img.png"
    )

    assert result == ""


@pytest.mark.unit
@patch("thm2org.media.requests.get")
def test_download_image_handles_connection_error(mock_get, tmp_path):
    mock_get.side_effect = requests.ConnectionError

    result = download_and_process_image(
        "http://example.com/test.png",
        tmp_path / "img.png"
    )

    assert result == ""


@pytest.mark.unit
@patch("thm2org.media.logger")
def test_download_image_logs_empty_url(
    mock_logger,
    tmp_path,
):
    result = download_and_process_image(
        "",
        tmp_path / "img.png",
    )

    assert result == ""

    mock_logger.warning.assert_called_once_with(
        "No image URL provided"
    )


@pytest.mark.unit
@patch("thm2org.media.logger")
def test_download_image_logs_cached_file(mock_logger, tmp_path):
    output = tmp_path / "img.png"
    output.touch()

    download_and_process_image(
        "http://example.com/test.png",
        output,
    )

    mock_logger.info.assert_called_once()


@pytest.mark.unit
@patch("thm2org.media.logger")
@patch("thm2org.media.requests.get")
def test_download_image_logs_network_failure(mock_get, mock_logger, tmp_path):
    mock_get.side_effect = requests.Timeout(
        "timeout"
    )

    result = download_and_process_image(
        "http://example.com/test.png",
        tmp_path / "img.png",
    )

    assert result == ""

    mock_logger.exception.assert_called_once()


@pytest.mark.unit
def test_download_task_images(tmp_path, monkeypatch):
    parsed: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task One",
                "description": "Desc",
                "questions": [],
                "images": [
                    "https://example.com/image1.png"
                ],
                "local_images": []
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": ""
    }

    called = []

    def mock_download(url, path):
        called.append((url, path))

    monkeypatch.setattr(
        "thm2org.media.download_and_process_image",
        mock_download,
    )

    download_task_images(
        parsed,
        tmp_path,
    )

    assert len(called) == 1


@pytest.mark.unit
@patch("thm2org.media.cairosvg.svg2png")
def test_convert_svg_to_png_success(mock_svg):
    mock_svg.return_value = b"png-bytes"

    result = convert_svg_to_png(b"<svg></svg>")

    assert result == b"png-bytes"
    mock_svg.assert_called_once_with(
        bytestring=b"<svg></svg>"
    )


@pytest.mark.unit
@patch("thm2org.media.cairosvg.svg2png")
def test_convert_svg_to_png_failure(mock_svg):
    mock_svg.return_value = None

    with pytest.raises(ValueError, match="SVG conversion failed"):
        convert_svg_to_png(b"<svg></svg>")


@pytest.mark.unit
def test_download_task_images_appends_local_image(tmp_path, monkeypatch):
    parsed: RoomDict = {
        "room_name": "Test Room",
        "tasks": [
            {
                "title": "Task 1",
                "description": "Desc",
                "questions": [],
                "images": ["https://example.com/image.png"],
                "local_images": [],
            }
        ],
        "path": None,
        "topic": None,
        "difficulty": None,
        "summary": "",
        "code": "",
        "hero_image": "",
        "icon": "",
    }

    def mock_download(url, path):
        _ = url, path
        return str(path)

    monkeypatch.setattr(
        "thm2org.media.download_and_process_image",
        mock_download,
    )

    download_task_images(parsed, tmp_path)

    assert parsed["tasks"][0]["local_images"] == [
        "assets/tasks/task1_img1.png"
    ]


@pytest.mark.unit
@patch("thm2org.media.Image.open")
@patch("thm2org.media.requests.get")
def test_download_and_process_image_expands_relative_url(mock_get, mock_open, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"fake-image-bytes"
    mock_response.headers = {"Content-Type": "image/png"}
    mock_response.raise_for_status = MagicMock()

    mock_get.return_value = mock_response

    mock_img = MagicMock()
    mock_img.convert.return_value = mock_img
    mock_open.return_value = mock_img

    output = tmp_path / "image.png"

    download_and_process_image(
        "/room-content/image.png",
        output
    )

    mock_get.assert_called_once_with(
        "https://tryhackme.com/room-content/image.png",
        timeout=30
    )


@pytest.mark.unit
@patch("thm2org.media.convert_svg_to_png")
@patch("thm2org.media.requests.get")
def test_download_image_handles_svg_conversion_failure(mock_get, mock_convert, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"<svg></svg>"
    mock_response.headers = {"Content-Type": "image/svg+xml"}
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    mock_convert.side_effect = Exception("conversion failed")

    output = tmp_path / "image.png"

    result = download_and_process_image(
        "https://example.com/image.svg",
        output,
    )

    assert result == ""


@pytest.mark.unit
@patch("thm2org.media.logger")
@patch("thm2org.media.Image.open")
@patch("thm2org.media.requests.get")
def test_download_and_process_image_handles_processing_failure(mock_get, mock_open, mock_logger, tmp_path):
    mock_response = MagicMock()
    mock_response.content = b"fake-image-bytes"
    mock_response.headers = {"Content-Type": "image/png"}
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    mock_open.side_effect = Exception("image decode failed")

    result = download_and_process_image(
        "https://example.com/test.png",
        tmp_path / "test.png"
    )

    assert result == ""

    mock_logger.exception.assert_called_once()
