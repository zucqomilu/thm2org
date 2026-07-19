import pytest
from medium.constants import H1, H2, PARAGRAPH, CODE, ITALIC, QUOTE, UL, BOLD
from medium.markdown_parser import parse_markdown


@pytest.mark.unit
def test_parse_markdown():
    markdown = """# Title

Paragraph

## Heading

Another paragraph.
"""

    assert parse_markdown(markdown) == [
        {
            "type": H1,
            "content": "Title",
        },
        {
            "type": PARAGRAPH,
            "content": "Paragraph",
            "formats": [],
        },
        {
            "type": H2,
            "content": "Heading",
        },
        {
            "type": PARAGRAPH,
            "content": "Another paragraph.",
            "formats": [],
        }
    ]


@pytest.mark.unit
def test_parse_markdown_inline_code():
    markdown = "Use `nmap`."

    assert parse_markdown(markdown) == [
        {
            "type": PARAGRAPH,
            "content": "Use nmap.",
            "formats": [
                {
                    "type": CODE,
                    "start": 4,
                    "end": 8,
                }
            ],
        }
    ]


@pytest.mark.unit
def test_parse_markdown_italic():
    markdown = "This is *italic*."

    assert parse_markdown(markdown) == [
        {
            "type": PARAGRAPH,
            "content": "This is italic.",
            "formats": [
                {
                    "type": ITALIC,
                    "start": 8,
                    "end": 14,
                }
            ],
        }
    ]


@pytest.mark.unit
def test_parse_quote():
    markdown = "> This is a quote."

    assert parse_markdown(markdown) == [
        {
            "type": QUOTE,
            "content": "This is a quote.",
        }
    ]


@pytest.mark.unit
def test_parse_markdown_unordered_list():
    markdown = """- First
- Second
- Third"""

    assert parse_markdown(markdown) == [
        {
            "type": UL,
            "items": [
                {
                    "content": "First",
                    "formats": [],
                },
                {
                    "content": "Second",
                    "formats": [],
                },
                {
                    "content": "Third",
                    "formats": [],
                },
            ],
        }
    ]


@pytest.mark.unit
def test_parse_markdown_unordered_list_with_formats():
    markdown = "- **Bold** and *italic*"

    assert parse_markdown(markdown) == [
        {
            "type": UL,
            "items": [
                {
                    "content": "Bold and italic",
                    "formats": [
                        {
                            "type": BOLD,
                            "start": 0,
                            "end": 4,
                        },
                        {
                            "type": ITALIC,
                            "start": 9,
                            "end": 15,
                        },
                    ],
                }
            ],
        }
    ]
