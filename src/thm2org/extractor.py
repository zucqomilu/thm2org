import os
import logging
from playwright.sync_api import sync_playwright
from thm2org.auth import is_session_valid, is_valid_room_data, is_valid_url


logger = logging.getLogger(__name__)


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

        def handle_response(response):
            try:
                if (
                    ("api/v2/rooms/tasks" in response.url
                     or "api/v2/rooms/details" in response.url)
                    and response.status == 200
                ):
                    data = response.json()

                    responses.append({
                        "url": response.url,
                        "status": response.status,
                        "data": data
                    })
                    print("Stored response:", responses[-1]["url"])

            except Exception:
                # Ignore bad JSON safely
                pass

        # Attach listener BEFORE navigation
        page.on("response", handle_response)

        # Navigate to room
        page.goto(url, timeout=60000)

        # Give time for async API calls to complete
        page.wait_for_timeout(5000)

        browser.close()

    return responses


def extract_room_details(responses: list) -> dict:
    for res in responses:
        if "api/v2/rooms/details" not in res["url"]:
            continue

        if res["status"] != 200:
            continue

        data = res.get("data")
        if not isinstance(data, dict):
            continue

        inner = data.get("data")
        if not isinstance(inner, dict):
            continue

        return {
            "room_name": inner.get("title", ""),
            "difficulty": inner.get("difficulty"),
            "topic": inner.get("type"),
            "summary": inner.get("description"),
            "hero_image": inner.get("headerImage") or inner.get("imageURL"),
            "code": inner.get("code"),  # useful later for URL
        }

    return {}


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

    details = extract_room_details(responses)
    tasks = extract_room_tasks(responses)
    
    return {
        "room_name": details.get("room_name", ""),
        "tasks": tasks,
        "details": details
    }


def extract_room(url: str, headless: bool) -> dict:
    if not is_valid_url(url):
        raise ValueError("Invalid URL")

    return fetch_room_data(url, headless)
    
