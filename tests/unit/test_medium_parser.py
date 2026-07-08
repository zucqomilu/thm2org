from medium.constants import H1, H2, PARAGRAPH
from medium.medium_parser import parse_markdown


def test_parse_markdown_headings():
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
        },
        {
            "type": H2,
            "content": "Heading",
        },
        {
            "type": PARAGRAPH,
            "content": "Another paragraph.",
        },
    ]
