import pytest
from medium.constants import H1, H2, PARAGRAPH, CODE, ITALIC, QUOTE, UL, BOLD, OL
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


@pytest.mark.unit
def test_parse_ordered_list():
    markdown = (
        "1. First item\n"
        "2. Second item\n"
        "3. Third item\n"
    )

    result = parse_markdown(markdown)

    assert result == [
        {
            "type": OL,
            "items": [
                {
                    "content": "First item",
                    "formats": [],
                },
                {
                    "content": "Second item",
                    "formats": [],
                },
                {
                    "content": "Third item",
                    "formats": [],
                },
            ],
        },
    ]


@pytest.mark.unit
def test_parse_ordered_list_between_paragraphs():
    markdown = (
        "Before the list.\n"
        "\n"
        "1. First item\n"
        "2. Second item\n"
        "\n"
        "After the list.\n"
    )

    result = parse_markdown(markdown)

    assert result == [
        {
            "type": PARAGRAPH,
            "content": "Before the list.",
            "formats": [],
        },
        {
            "type": OL,
            "items": [
                {
                    "content": "First item",
                    "formats": [],
                },
                {
                    "content": "Second item",
                    "formats": [],
                },
            ],
        },
        {
            "type": PARAGRAPH,
            "content": "After the list.",
            "formats": [],
        },
    ]
