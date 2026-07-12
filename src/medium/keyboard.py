from time import sleep

from pynput.keyboard import Controller, Key


keyboard = Controller()


def wait_for_user(seconds: int = 5):
    print(f"Switch to the Medium editor. Starting in {seconds} seconds...")
    sleep(seconds)


def press_enter():
    keyboard.press(Key.enter)
    keyboard.release(Key.enter)

    
def ctrl_v():
    sleep(.1)
    with keyboard.pressed(Key.ctrl):
        keyboard.press("v")
        keyboard.release("v")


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


def ctrl_b():
    with keyboard.pressed(Key.ctrl):
        keyboard.press("b")
        keyboard.release("b")


def ctrl_i():
    with keyboard.pressed(Key.ctrl):
        keyboard.press("i")
        keyboard.release("i")


def ctrl_alt(number: str):
    with keyboard.pressed(Key.ctrl):
        with keyboard.pressed(Key.alt):
            keyboard.press(number)
            keyboard.release(number)
