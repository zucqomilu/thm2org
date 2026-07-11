import re

from medium.constants import BOLD


BOLD_PATTERN = re.compile(r"\*\*(.+?)\*\*")


def parse_paragraph(text: str) -> dict:
    content = ""
    formats = []

    position = 0

    for match in BOLD_PATTERN.finditer(text):
        start, end = match.span()

        # Text before the bold section
        content += text[position:start]

        # Start index in the final plain text
        format_start = len(content)

        bold_text = match.group(1)

        content += bold_text

        formats.append({
            "type": BOLD,
            "start": format_start,
            "end": format_start + len(bold_text),
        })

        position = end

    content += text[position:]

    return {
        "content": content,
        "formats": formats,
    }
