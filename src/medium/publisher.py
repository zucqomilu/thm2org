from time import sleep
from pathlib import Path

from medium.keyboard import (
    ctrl_alt,
    ctrl_end,
    press_backtick,
    wait_for_user,
    press_enter,
    ctrl_b,
    press_right,
    ctrl_i,
    ctrl_k,
    start_code_block,
    press_down,
    press_up,
    press_backspace,
    type_bullet,
    type_numbered_item,
    ctrl_l,
    press_left,
    shift_left,
    ctrl_home,
)
from medium.markdown_parser import parse_markdown
from medium.constants import H1, H2, BOLD, PARAGRAPH, CODE, ITALIC, LINK, QUOTE, UL, OL, IMAGE
from medium.clipboard import paste
from medium.vision import click_plus, click_camera, click_alt_text, click_code_language, click_none


def wait_for_ui():
    sleep(.5)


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


def set_code_language_none():
    wait_for_ui()
    click_code_language()
    wait_for_ui()
    click_none()
    wait_for_ui()


def insert_code_block(block):
    start_code_block()
    paste(block["content"])
    set_code_language_none()
    press_down()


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


def upload_image(path):
    wait_for_ui()
    click_plus()
    wait_for_ui()
    click_camera()
    wait_for_ui()
    ctrl_l()
    paste(path)
    press_enter()
    wait_for_ui()


def insert_image_caption(caption):
    paste(caption)


def focus_uploaded_image():
    ctrl_home()
    press_up()
    press_down()
    wait_for_ui()


def insert_image_alt_text(alt):
    focus_uploaded_image()
    click_alt_text()
    wait_for_ui()
    paste(alt)
    press_enter()


def insert_image(block):
    upload_image(block["path"])

    if block["caption"]:
        insert_image_caption(block["caption"])

    if block["alt"]:
        insert_image_alt_text(block["alt"])

    ctrl_end()


def insert_paragraph(block):
    paste(block["content"])
    format_paragraph(block)
    press_enter()


def format_paragraph(block):
    paragraph_length = len(block["content"])

    for fmt in reversed(block["formats"]):
        chars_after = paragraph_length - fmt["end"]
        selection_length = fmt["end"] - fmt["start"]

        press_left(chars_after)
        shift_left(selection_length)

        if fmt["type"] == BOLD:
            ctrl_b()

        elif fmt["type"] == CODE:
            press_backtick()

        elif fmt["type"] == ITALIC:
            ctrl_i()

        elif fmt["type"] == LINK:
            insert_link(fmt["url"])

        press_right(chars_after + 1)
        wait_for_ui()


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

    elif block["type"] == IMAGE:
        insert_image(block)

    
def publish(markdown_file: str):
    markdown_path = Path(markdown_file)

    blocks = parse_markdown(
        markdown_path.read_text(encoding="utf-8"),
        base_dir=markdown_path.parent,
    )

    wait_for_user()

    for block in blocks:
        insert_block(block)
