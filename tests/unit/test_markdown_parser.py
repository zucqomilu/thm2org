import pytest
from medium.constants import H1, H2, PARAGRAPH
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
