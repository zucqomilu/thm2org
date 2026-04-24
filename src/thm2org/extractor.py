import os
import logging
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse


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


def collect_responses(url: str, headless: bool) -> list:
    storage_path = "storage_state.json"
    responses = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)

        if os.path.exists(storage_path):
            context = browser.new_context(storage_state=storage_path)
        else:
            context = browser.new_context()

        page = context.new_page()

        def handle_response(response):
            responses.append(response)

        page.on("response", handle_response)

        page.goto(url, timeout=60000)
        page.wait_for_timeout(5000)

        browser.close()

    return responses


def extract_room_tasks(responses: list) -> dict:
    for response in responses:
        if "api/v2/rooms/tasks" not in response.url:
            continue

        if response.status != 200:
            continue

        data = None

        try:
            data = response.json()
        except Exception as e:
            logger.warning("Invalid JSON: %s", e)

        if not isinstance(data, dict):
            continue

        tasks = data.get("data")

        if not isinstance(tasks, list):
            continue

        return data

    return {}


def fetch_room_data(url: str, headless: bool) -> dict:
    responses = collect_responses(url, headless)
    return extract_room_tasks(responses)


def extract_room(url: str, headless: bool) -> dict:
    if not is_valid_url(url):
        raise ValueError("Invalid URL")

    return fetch_room_data(url, headless)
    
    
