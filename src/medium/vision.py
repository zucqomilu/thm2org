import time
import cv2
import numpy as np

from pathlib import Path
from mss import mss
from pynput.mouse import Button, Controller
from medium.constants import PLUS_TEMPLATE, CAMERA_TEMPLATE, ALT_TEXT_TEMPLATE, CODE_LANGUAGE_TEMPLATE, NONE_TEMPLATE


mouse = Controller()


def click_plus():
    click_image(PLUS_TEMPLATE)


def click_camera():
    click_image(CAMERA_TEMPLATE)


def click_alt_text():
    click_image(ALT_TEXT_TEMPLATE)


def click_code_language():
    click_image(CODE_LANGUAGE_TEMPLATE)


def click_none():
    click_image(NONE_TEMPLATE, threshold=0.8)


def click_image(template_path: Path,
                threshold: float = 0.9,
                retries: int = 20,
                delay: float = 0.1):

    template = cv2.imread(str(template_path))

    if template is None:
        raise FileNotFoundError(template_path)

    h, w = template.shape[:2]

    if retries <= 0:
        raise ValueError("retries must be greater than 0")

    max_val = 0.0

    with mss() as sct:
        for _ in range(retries):
            screenshot = np.array(sct.grab(sct.monitors[1]))
            screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2BGR)

            result = cv2.matchTemplate(
                screenshot,
                template,
                cv2.TM_CCOEFF_NORMED,
            )

            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val >= threshold:
                x = max_loc[0] + w // 2
                y = max_loc[1] + h // 2

                mouse.position = (x, y)
                mouse.click(Button.left)
                return

            time.sleep(delay)

    raise RuntimeError(
        f"Could not find '{template_path}' "
        f"(best confidence={max_val:.2f}, threshold={threshold:.2f})"
    )
