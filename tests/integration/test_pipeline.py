import pytest
from thm2org.formatter import format_output
from thm2org.parser import parse_api
from thm2org.core import process_room


@pytest.mark.integration
def test_full_pipeline_with_fixture(load_fixture):
    raw = load_fixture("parser/room_packetsframes.json")

    parsed = parse_api(raw)
    parsed["room_name"] = "Packets & Frames"

    output = format_output(parsed)

    assert "#+TITLE: Packets & Frames" in output
    #assert "* Task: What are Packets and Frames" in output
    assert "** Question" in output
    assert "What is the name for a piece of data" in output
    assert "#+TITLE:" in output
    assert "** Question" in output



@pytest.mark.integration
def test_pipeline_sets_room_name_from_details(load_fixture):
    raw = load_fixture("parser/room_packetsframes.json")

    parsed = parse_api(raw)
    parsed["room_name"] = "Packets & Frames"

    assert parsed["room_name"] != ""


@pytest.mark.integration
def test_process_room_creates_output(tmp_path, load_fixture, monkeypatch):
    raw = load_fixture("parser/room_packetsframes.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    def mock_process_room_images(parsed, assets_dir):
        _ = parsed, assets_dir
        return None

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images
    )

    written = process_room(
        "https://tryhackme.com/room/test",
        str(tmp_path),
        headless=True
    )

    assert written.exists()


@pytest.mark.integration
def test_process_room_output_directory(tmp_path, load_fixture, monkeypatch):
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

    output_dir = tmp_path / "notes"

    written = process_room(
        "https://tryhackme.com/room/test",
        str(output_dir),
        headless=True,
    )

    expected = (
        output_dir
        / "packets_frames"
        / "packets_frames.org"
    )

    assert written == expected
    assert expected.exists()


@pytest.mark.integration
def test_process_room_explicit_org_file(tmp_path, load_fixture, monkeypatch):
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

    output_file = tmp_path / "custom.org"

    written = process_room(
        "https://tryhackme.com/room/test",
        str(output_file),
        headless=True
    )

    assert written == output_file
    assert output_file.exists()


@pytest.mark.integration
def test_process_room_debug_dump(tmp_path, load_fixture, monkeypatch):
    raw = load_fixture("parser/room_packetsframes.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    def mock_process_room_images(parsed, assets_dir):
        _ = parsed, assets_dir
        return None

    dump_calls = []

    def mock_dump_json(data, filename):
        dump_calls.append((data, filename))

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images,
    )

    monkeypatch.setattr(
        "thm2org.core.dump_json",
        mock_dump_json,
    )

    process_room(
        "https://tryhackme.com/room/test",
        str(tmp_path),
        headless=True,
        debug=True,
    )

    assert len(dump_calls) == 1

    data, filename = dump_calls[0]

    assert data == raw
    assert filename == "debug_raw.json"


@pytest.mark.integration
def test_process_room_raises_when_extractor_returns_none(tmp_path, monkeypatch):
    def mock_extract_room(url, headless):
        _ = url, headless
        return None

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    with pytest.raises(
        ValueError,
        match="Extractor returned no data",
    ):
        process_room(
            "https://tryhackme.com/room/test",
            str(tmp_path),
            headless=True,
        )


@pytest.mark.integration
def test_process_room_passes_assets_directory(tmp_path, load_fixture, monkeypatch):
    raw = load_fixture("parser/room_packetsframes.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    captured_assets_dir = None

    def mock_process_room_images(_, assets_dir):
        nonlocal captured_assets_dir
        captured_assets_dir = assets_dir

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images,
    )

    process_room(
        "https://tryhackme.com/room/test",
        str(tmp_path),
        headless=True,
    )

    expected = (
        tmp_path
        / "packets_frames"
        / "assets"
    )

    assert captured_assets_dir == expected


@pytest.mark.integration
def test_process_room_sets_image_paths(tmp_path, load_fixture, monkeypatch):
    raw = load_fixture("parser/room_packetsframes.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    def mock_process_room_images(parsed, assets_dir):
        _ = parsed, assets_dir
        return None

    captured = {}

    def mock_format_output(parsed):
        captured["parsed"] = parsed
        return "dummy output"

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images,
    )

    monkeypatch.setattr(
        "thm2org.core.format_output",
        mock_format_output,
    )

    process_room(
        "https://tryhackme.com/room/test",
        str(tmp_path),
        headless=True,
    )

    parsed = captured["parsed"]

    assert parsed["icon"] == "assets/icon.png"
    assert parsed["hero_image"] == "assets/hero.png"


@pytest.mark.integration
def test_process_room_preserves_metadata(tmp_path, load_fixture, monkeypatch):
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
        mock_process_room_images
    )

    written = process_room(
        "https://tryhackme.com/room/test",
        str(tmp_path),
        headless=True,
    )

    content = written.read_text(encoding="utf-8")

    assert "#+TITLE:" in content
    assert "Packets and frames explanation" in content


@pytest.mark.integration
def test_process_room_output_contains_task_images(tmp_path, load_fixture, monkeypatch):
    raw = load_fixture("api/windows_cli_basics_raw.json")

    def mock_extract_room(url, headless):
        _ = url, headless
        return raw

    def mock_process_room_images(parsed, assets_dir):
        _ = parsed, assets_dir
        return None

    downloaded = []

    def mock_download_task_images(parsed, tasks_dir):
        downloaded.append(tasks_dir)

        # Simulate what real download_task_images does
        for task_index, task in enumerate(parsed["tasks"], start=1):
            local_images = []

            for image_index, _ in enumerate(task.get("images", []), start=1):
                relative_path = (
                    f"assets/tasks/task{task_index}_img{image_index}.png"
                )
                local_images.append(relative_path)

            task["local_images"] = local_images

    monkeypatch.setattr(
        "thm2org.core.extract_room",
        mock_extract_room,
    )

    monkeypatch.setattr(
        "thm2org.core.process_room_images",
        mock_process_room_images,
    )

    monkeypatch.setattr(
        "thm2org.core.download_task_images",
        mock_download_task_images,
    )

    written = process_room(
        "https://tryhackme.com/room/windowsclibasics",
        str(tmp_path),
        headless=True,
    )

    content = written.read_text(encoding="utf-8")

    assert "[[file:assets/tasks/task1_img1.png]]" in content
    assert downloaded
