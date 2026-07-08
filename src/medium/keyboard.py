from time import sleep

from pynput.keyboard import Controller, Key


keyboard = Controller()


def wait_for_user(seconds: int = 5):
    print(f"Switch to the Medium editor. Starting in {seconds} seconds...")
    sleep(seconds)


def press_enter():
    keyboard.press(Key.enter)
    keyboard.release(Key.enter)


def press_down():
    keyboard.press(Key.down)
    keyboard.release(Key.down)


def press_home():
    keyboard.press(Key.home)
    keyboard.release(Key.home)


def press_delete():
    keyboard.press(Key.delete)
    keyboard.release(Key.delete)


def delete_chars(count: int):
    for _ in range(count):
        press_delete()


def ctrl_alt(number: str):
    with keyboard.pressed(Key.ctrl):
        with keyboard.pressed(Key.alt):
            keyboard.press(number)
            keyboard.release(number)
