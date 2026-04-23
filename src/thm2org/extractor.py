import os
import logging
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from thm2org.parser import parse_api


logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def save_login_state(path: str = "storage_state.json"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # MUST be visible
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://tryhackme.com/login")

        print("\n👉 Log in manually in the opened browser...")
        print("👉 Press ENTER here when done\n")

        input()

        context.storage_state(path=path)
        browser.close()

        print(f"✅ Session saved to {path}")


def extract_tasks_from_response(url: str, status: int, json_data: dict | None) -> dict:
    if "api/v2/rooms/tasks" not in url:
        return {}

    if status != 200:
        return {}

    if not isinstance(json_data, dict):
        return {}

    return json_data


def fetch_room_data(url: str, headless: bool) -> dict:
    storage_path = "storage_state.json"
    data = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)

        if os.path.exists(storage_path):
            context = browser.new_context(storage_state=storage_path)
        else:
            context = browser.new_context()

        page = context.new_page()

        def handle_response(response):
            nonlocal data

            try:
                data = response.json()
            except Exception as e:
                logger.warning("Failed to parse API response: %s", e)

            result = extract_tasks_from_response(
                response.url,
                response.status,
                data
            )

            if result:
                data = result

        page.on("response", handle_response)

        page.goto(url, timeout=60000)
        page.wait_for_timeout(5000)

        browser.close()

    return data


def extract_room(url: str, headless: bool) -> dict:
    _ = headless
    if not is_valid_url(url):
        raise ValueError("Invalid URL")

    raw_data = fetch_room_data(url, headless)
    
    return parse_api(raw_data)
