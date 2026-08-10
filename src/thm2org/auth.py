import logging
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from thm2org.utils import apply_stealth
from thm2org.config import STORAGE_STATE


logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_valid_room_data(data: dict) -> bool:
    tasks = data.get("data")
    if not isinstance(tasks, list):
        return False

    for task in tasks:
        if not isinstance(task, dict):
            return False

        if not isinstance(task.get("title"), str):
            return False

        if not isinstance(task.get("description"), str):
            return False

        questions = task.get("questions")
        if not isinstance(questions, list):
            return False

        for q in questions:
            if not isinstance(q, dict):
                return False

            if not isinstance(q.get("question"), str):
                return False

            # optional fields
            if "hint" in q and not isinstance(q["hint"], (str, type(None))):
                return False

            progress = q.get("progress")
            if progress is not None:
                if not isinstance(progress, dict):
                    return False

                submission = progress.get("submission")
                if submission is not None and not isinstance(submission, str):
                    return False

    return True


def is_session_valid(responses: list) -> bool:
    for res in responses:
        if "api/v2/rooms/tasks" not in res["url"]:
            continue

        if res["status"] in (401, 403):
            logger.warning("Session invalid: received status %s", res["status"])
            return False

        if res["status"] == 200:
            data = res.get("data")

            if not isinstance(data, dict):
                logger.error("Session validation received non-dict response")
                return False

            if is_valid_room_data(data):
                logger.info("Session validation successful")
                return True

    logger.warning("No valid room task response found during session validation")
    return False


def save_login_state(path: Path = STORAGE_STATE):
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with sync_playwright() as p:
            logger.info("Starting TryHackMe login flow")
        
            browser = p.chromium.launch(channel="chrome", headless=False)  # MUST be visible
            context = browser.new_context()
            page = context.new_page()

            apply_stealth(page)

            logger.info("Opening TryHackMe login page")
        
            page.goto("https://tryhackme.com/login")

            print("\n👉 Log in manually in the opened browser...")
            print("👉 Press ENTER here when done\n")

            input()

            logger.info("Saving Playwright session state to %s", path)
        
            context.storage_state(path=path)
            browser.close()

            logger.info("Session saved successfully")
        
            print(f"✅ Session saved to {path}")
            
    except Exception:
        logger.exception("Failed to save login state")
        raise
