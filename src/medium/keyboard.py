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


def press_down():
    keyboard.press(Key.down)
    keyboard.release(Key.down)


def press_up():
    keyboard.press(Key.up)
    keyboard.release(Key.up)


def press_backtick():
    keyboard.press("`")
    keyboard.release("`")


def press_backspace():
    keyboard.press(Key.backspace)
    keyboard.release(Key.backspace)


def type_bullet():
    with keyboard.pressed(Key.shift):
        keyboard.press("0")
        keyboard.release("0")
        
    keyboard.press(Key.space)
    keyboard.release(Key.space)


def type_numbered_item():
    keyboard.press("1")
    keyboard.release("1")

    keyboard.press(".")
    keyboard.release(".")

    keyboard.press(Key.space)
    keyboard.release(Key.space)


def start_code_block():
    for _ in range(3):
        press_backtick()


def press_right(times=1):
    for _ in range(times):
        keyboard.press(Key.right)
        keyboard.release(Key.right)


def shift_right(times=1):
    with keyboard.pressed(Key.shift):
        for _ in range(times):
            keyboard.press(Key.right)
            keyboard.release(Key.right)


def press_left(times=1):
    for _ in range(times):
        keyboard.press(Key.left)
        keyboard.release(Key.left)


def shift_left(times=1):
    with keyboard.pressed(Key.shift):
        for _ in range(times):
            keyboard.press(Key.left)
            keyboard.release(Key.left)


def hotkey(*keys):
    for key in keys:
        keyboard.press(key)
        sleep(.2)

    for key in reversed(keys):
        keyboard.release(key)
        sleep(.2)


def ctrl_v():
    hotkey(Key.ctrl, "v")


def ctrl_b():
    hotkey(Key.ctrl, "b")


def ctrl_i():
    hotkey(Key.ctrl, "i")


def ctrl_k():
    hotkey(Key.ctrl, "k")

    
def ctrl_l():
    hotkey(Key.ctrl, "l")


def ctrl_alt(number: str):
    hotkey(Key.ctrl, Key.alt, number)


def ctrl_end():
    hotkey(Key.ctrl, Key.end)


def ctrl_home():
    hotkey(Key.ctrl, Key.home)
