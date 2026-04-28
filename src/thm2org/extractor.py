import os
import logging
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from thm2org.auth import is_session_valid, is_valid_room_data


logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def collect_responses(url: str, headless: bool) -> list:
    storage_path = "storage_state.json"
    responses = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)

        context = (
            browser.new_context(storage_state=storage_path)
            if os.path.exists(storage_path)
            else browser.new_context()
        )

        page = context.new_page()

        try:
            with page.expect_response(
                lambda r: "api/v2/rooms/tasks" in r.url and r.status == 200,
                timeout=20000
            ) as resp_info:

                page.goto(url, timeout=60000)

            response = resp_info.value

            responses.append({
                "url": response.url,
                "status": response.status,
                "data": response.json()
            })

        except Exception as e:
            print(f"Failed to capture tasks response: {e}")
            
        browser.close()

    return responses


def extract_room_tasks(responses: list) -> dict:
    for res in responses:
        if "api/v2/rooms/tasks" not in res["url"]:
            continue

        if res["status"] != 200:
            continue

        data = res.get("data")

        if not isinstance(data, dict):
            continue

        if not is_valid_room_data(data):
            continue

        return data

    return {}


def fetch_room_data(url: str, headless: bool) -> dict:
    responses = collect_responses(url, headless)
    
    if not is_session_valid(responses):
        raise RuntimeError("Session expired")

    return extract_room_tasks(responses)


def extract_room(url: str, headless: bool) -> dict:
    if not is_valid_url(url):
        raise ValueError("Invalid URL")

    return fetch_room_data(url, headless)
    
