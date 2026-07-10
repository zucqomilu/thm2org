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

        
def ctrl_alt(number: str):
    with keyboard.pressed(Key.ctrl):
        with keyboard.pressed(Key.alt):
            keyboard.press(number)
            keyboard.release(number)
