import re

from medium.constants import BOLD, CODE, ITALIC, LINK


INLINE_PATTERN = re.compile(
    r"\[(.+?)\]\((.+?)\)|\*\*(.+?)\*\*|`(.+?)`|\*(.+?)\*"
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
            format_type = LINK
            extra = {
                "url": match.group(2),
            }

        elif match.group(3):
            inline_text = match.group(3)
            format_type = BOLD
            extra = {}

        elif match.group(4):
            inline_text = match.group(4)
            format_type = CODE
            extra = {}

        else:
            inline_text = match.group(5)
            format_type = ITALIC
            extra = {}


        content += inline_text

        fmt = {
            "type": format_type,
            "start": format_start,
            "end": format_start + len(inline_text),
        }

        fmt.update(extra)

        formats.append(fmt)

        position = end

    content += text[position:]

    return {
        "content": content,
        "formats": formats,
    }
