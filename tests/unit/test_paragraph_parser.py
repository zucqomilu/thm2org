import pytest

from medium.constants import BOLD, CODE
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


@pytest.mark.unit
def test_parse_paragraph_inline_code():
    assert parse_paragraph(
        "Use `nmap` here."
    ) == {
        "content": "Use nmap here.",
        "formats": [
            {
                "type": CODE,
                "start": 4,
                "end": 8,
            }
        ],
    }


@pytest.mark.unit
def test_parse_paragraph_bold_and_code():
    assert parse_paragraph(
        "This has **bold** and `code`."
    ) == {
        "content": "This has bold and code.",
        "formats": [
            {
                "type": BOLD,
                "start": 9,
                "end": 13,
            },
            {
                "type": CODE,
                "start": 18,
                "end": 22,
            },
        ],
    }
