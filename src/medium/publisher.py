from pathlib import Path

from medium.keyboard import ctrl_alt, press_backtick, wait_for_user, press_enter, ctrl_b, press_home, press_right, shift_right, press_end, ctrl_i, ctrl_k, start_code_block, press_down, press_backspace, type_bullet, type_numbered_item
from medium.markdown_parser import parse_markdown
from medium.constants import H1, H2, BOLD, PARAGRAPH, CODE, ITALIC, LINK, QUOTE, UL, OL
from medium.clipboard import paste


def insert_heading(block, number):
    paste(block["content"])
    ctrl_alt(number)
    press_enter()


def insert_quote(block):
    paste(block["content"])
    ctrl_alt("5")
    press_enter()


def insert_link(url):
    ctrl_k()
    paste(url)
    press_enter()


def insert_code_block(block):
    start_code_block()
    paste(block["content"])
    press_down()
    

def insert_paragraph(block):
    paste(block["content"])
    format_paragraph(block)
    press_enter()


def insert_unordered_list(block):
    type_bullet()
    for item in block["items"]:
        paste(item["content"])
        format_paragraph(item)
        press_enter()

    press_backspace()


def insert_numbered_list(block):
    type_numbered_item()
    for item in block["items"]:
        paste(item["content"])
        format_paragraph(item)
        press_enter()

    press_backspace()


def format_paragraph(block):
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
        insert_heading(block, "1")

    elif block["type"] == H2:
        insert_heading(block, "2")

    elif block["type"] == PARAGRAPH:
        insert_paragraph(block)

    elif block["type"] == QUOTE:
        insert_quote(block)

    elif block["type"] == CODE:
        insert_code_block(block)

    elif block["type"] == UL:
        insert_unordered_list(block)

    elif block["type"] == OL:
        insert_numbered_list(block)

    
def publish(markdown_file: str):

    markdown = Path(markdown_file).read_text(encoding="utf-8")

    blocks = parse_markdown(markdown)

    wait_for_user()

    for block in blocks:
        insert_block(block)
