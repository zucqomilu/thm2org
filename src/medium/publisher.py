from pathlib import Path

from medium.keyboard import ctrl_alt, press_backtick, wait_for_user, press_enter, ctrl_b, press_home, press_right, shift_right, press_end, ctrl_i, ctrl_k
from medium.markdown_parser import parse_markdown
from medium.constants import H1, H2, BOLD, PARAGRAPH, CODE, ITALIC, LINK, QUOTE
from medium.clipboard import paste


def insert_link(url):
    ctrl_k()
    paste(url)
    press_enter()


def insert_paragraph(block):
    paste(block["content"])

    for fmt in block["formats"]:
        press_home()
        press_right(fmt["start"])
        shift_right(fmt["end"] - fmt["start"])
            
        if fmt["type"] == BOLD:
            ctrl_b()
        
        elif fmt["type"] == CODE:
            press_backtick()
        
        elif fmt["type"] == ITALIC:
            ctrl_i()

        elif fmt["type"] == LINK:
            insert_link(fmt["url"])
            
    press_end()


def insert_block(block):
    if block["type"] == H1:
        paste(block["content"])
        ctrl_alt("1")

    elif block["type"] == H2:
        paste(block["content"])
        ctrl_alt("2")

    elif block["type"] == PARAGRAPH:
        insert_paragraph(block)

    elif block["type"] == QUOTE:
        paste(block["content"])
        ctrl_alt("5")

    press_enter()

    
def publish(markdown_file: str):

    markdown = Path(markdown_file).read_text(encoding="utf-8")

    blocks = parse_markdown(markdown)

    wait_for_user()

    for block in blocks:
        insert_block(block)
