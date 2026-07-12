import re

from medium.constants import BOLD, CODE, ITALIC


INLINE_PATTERN = re.compile(
    r"\*\*(.+?)\*\*|`(.+?)`|\*(.+?)\*"
)


def parse_paragraph(text: str) -> dict:
    content = ""
    formats = []

    position = 0

    for match in INLINE_PATTERN.finditer(text):
        start, end = match.span()

        # Text before the bold section
        content += text[position:start]

        # Start index in the final plain text
        format_start = len(content)

        if match.group(1):
            inline_text = match.group(1)
            format_type = BOLD

        elif match.group(2):
            inline_text = match.group(2)
            format_type = CODE

        else:
            inline_text = match.group(3)
            format_type = ITALIC


        content += inline_text

        formats.append({
            "type": format_type,
            "start": format_start,
            "end": format_start + len(inline_text),
        })

        position = end

    content += text[position:]

    return {
        "content": content,
        "formats": formats,
    }
