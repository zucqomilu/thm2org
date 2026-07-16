from time import sleep

from pynput.keyboard import Controller, Key


keyboard = Controller()


def wait_for_user(seconds: int = 5):
    print(f"Switch to the Medium editor. Starting in {seconds} seconds...")
    sleep(seconds)


def press_enter():
    keyboard.press(Key.enter)
    keyboard.release(Key.enter)


def press_home():
    keyboard.press(Key.home)
    keyboard.release(Key.home)


def press_end():
    keyboard.press(Key.end)
    keyboard.release(Key.end)


def press_right(times=1):
    for _ in range(times):
        keyboard.press(Key.right)
        keyboard.release(Key.right)


def shift_right(times=1):
    with keyboard.pressed(Key.shift):
        for _ in range(times):
            keyboard.press(Key.right)
            keyboard.release(Key.right)

        
def press_backtick():
    keyboard.press("`")
    keyboard.release("`")


def ctrl_v():
    ctrl_key("v")


def ctrl_b():
    ctrl_key("b")


def ctrl_i():
    ctrl_key("i")


def ctrl_k():
    ctrl_key("k")


def ctrl_key(key: str):
    keyboard.press(Key.ctrl)
    sleep(.2)

    keyboard.press(key)
    sleep(.2)

    keyboard.release(key)
    keyboard.release(Key.ctrl)
    sleep(.2)


def ctrl_alt(number: str):
    with keyboard.pressed(Key.ctrl):
        with keyboard.pressed(Key.alt):
            keyboard.press(number)
            keyboard.release(number)
