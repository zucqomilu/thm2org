from pathlib import Path

from medium.keyboard import ctrl_alt, press_down, wait_for_user, press_home, delete_chars
from medium.medium_parser import parse_markdown
from medium.constants import H1, H2


def format_heading(block):
    if block["type"] == H1:
        ctrl_alt("1")
        press_home()
        delete_chars(2)

    elif block["type"] == H2:
        ctrl_alt("2")
        press_home()
        delete_chars(3)


def publish(markdown_file: str):

    markdown = Path(markdown_file).read_text(encoding="utf-8")

    blocks = parse_markdown(markdown)

    wait_for_user()

    for block in blocks:
        format_heading(block)
        press_down()
