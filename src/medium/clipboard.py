import pyperclip

from medium.keyboard import ctrl_v


def paste(text: str):
    pyperclip.copy(text)
    ctrl_v()
