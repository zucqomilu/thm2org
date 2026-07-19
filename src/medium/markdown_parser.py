from medium.constants import H1, H2, PARAGRAPH, CODE, QUOTE, UL
from medium.paragraph_parser import parse_paragraph


def parse_markdown(markdown: str) -> list[dict]:
    blocks = []

    in_code_block = False
    code_lines = []

    lines = markdown.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i]
        text = line.rstrip()

        if text.startswith("```"):
            if in_code_block:
                blocks.append({
                    "type": CODE,
                    "content": "\n".join(code_lines),
                })
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True

            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        if not text.strip():
            i += 1
            continue

        if text.startswith("## "):
            blocks.append({
                "type": H2,
                "content": text[3:],
            })

        elif text.startswith("# "):
            blocks.append({
                "type": H1,
                "content": text[2:],
            })

        elif text.startswith("> "):
            blocks.append({
                "type": QUOTE,
                "content": text[2:],
            })

        elif text.startswith("- "):
            items = []

            while i < len(lines) and lines[i].startswith("- "):
                paragraph = parse_paragraph(lines[i][2:])

                items.append({
                    "content": paragraph["content"],
                    "formats": paragraph["formats"],
                })

                i += 1

            blocks.append({
                "type": UL,
                "items": items,
            })

            continue

        else:
            paragraph = parse_paragraph(text)
            blocks.append({
                "type": PARAGRAPH,
                "content": paragraph["content"],
                "formats": paragraph["formats"],
            })

        i += 1

    return blocks
