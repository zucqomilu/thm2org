from medium.constants import H1, H2, PARAGRAPH, CODE


def parse_markdown(markdown: str) -> list[dict]:
    blocks = []
    lines = markdown.splitlines()

    in_code_block = False
    code_lines = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            if in_code_block:
                blocks.append({
                    "type": CODE,
                    "content": "\n".join(code_lines)
                })
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not stripped:
            continue

        if stripped.startswith("# "):
            blocks.append({
                "type": H1,
                "content": stripped[2:]
            })
            continue

        if stripped.startswith("## "):
            blocks.append({
                "type": H2,
                "content": stripped[3:]
            })
            continue

        blocks.append({
            "type": PARAGRAPH,
            "content": stripped
        })

    return blocks
