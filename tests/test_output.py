import pytest
from thm2org.core import write_output
#from pathlib import Path


def test_write_output_creates_file(tmp_path):
    file_path = tmp_path / "test.org"
    content = "Hello Org"

    write_output(str(file_path), content)

    assert file_path.exists()
    assert file_path.read_text() == "Hello Org"

    
def test_write_output_overwrites_file(tmp_path):
    file_path = tmp_path / "test.org"

    file_path.write_text("Old content")

    write_output(str(file_path), "New content")

    assert file_path.read_text() == "New content"


def test_write_output_invalid_path():
    with pytest.raises(Exception):
        write_output("/invalid/path/test.org", "content")


def test_write_output_creates_directories(tmp_path):
    file_path = tmp_path / "nested" / "dir" / "test.org"

    write_output(str(file_path), "content")

    assert file_path.exists()


def test_write_output_returns_path(tmp_path):
    file_path = tmp_path / "test.org"

    result = write_output(str(file_path), "content")

    assert result == str(file_path)
