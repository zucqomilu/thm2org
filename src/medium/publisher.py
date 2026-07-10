from pathlib import Path

from medium.keyboard import ctrl_alt, wait_for_user, press_enter
from medium.markdown_parser import parse_markdown
from medium.constants import H1, H2
from medium.clipboard import paste


def insert_block(block):

    paste(block["content"])

    if block["type"] == H1:
        ctrl_alt("1")

    elif block["type"] == H2:
        ctrl_alt("2")

    press_enter()

    
def publish(markdown_file: str):

    markdown = Path(markdown_file).read_text(encoding="utf-8")

    blocks = parse_markdown(markdown)

    wait_for_user()

    for block in blocks:
        insert_block(block)
