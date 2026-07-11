import pytest

from medium.constants import BOLD
from medium.paragraph_parser import parse_paragraph


@pytest.mark.unit
def test_plain_text():
    assert parse_paragraph("Hello") == {
        "content": "Hello",
        "formats": [],
    }


@pytest.mark.unit
def test_single_bold():
    assert parse_paragraph(
        "This is **important**."
    ) == {
        "content": "This is important.",
        "formats": [
            {
                "type": BOLD,
                "start": 8,
                "end": 17,
            }
        ],
    }

@pytest.mark.unit
def test_multiple_bold():
    assert parse_paragraph(
        "**one** and **two**"
    ) == {
        "content": "one and two",
        "formats": [
            {
                "type": BOLD,
                "start": 0,
                "end": 3,
            },
            {
                "type": BOLD,
                "start": 8,
                "end": 11,
            },
        ],
    }

@pytest.mark.unit
def test_only_bold():
    assert parse_paragraph(
        "**important**"
    ) == {
        "content": "important",
        "formats": [
            {
                "type": BOLD,
                "start": 0,
                "end": 9,
            }
        ],
    }


@pytest.mark.unit
def test_bold_offsets():
    assert parse_paragraph("Hello **world**!") == {
        "content": "Hello world!",
        "formats": [
            {
                "type": BOLD,
                "start": 6,
                "end": 11,
            }
        ],
    }
