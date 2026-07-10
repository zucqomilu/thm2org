from medium.constants import H1, H2, PARAGRAPH, CODE


def parse_markdown(markdown: str) -> list[dict]:
    blocks = []

    in_code_block = False
    code_lines = []

    for line in markdown.splitlines():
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

            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not text.strip():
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

        else:
            blocks.append({
                "type": PARAGRAPH,
                "content": text,
            })

    return blocks
