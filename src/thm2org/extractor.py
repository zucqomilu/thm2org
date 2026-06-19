import os
import logging
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from thm2org.auth import is_session_valid, is_valid_room_data, is_valid_url
from thm2org.utils import apply_stealth


logger = logging.getLogger(__name__)


def dump_response_fixture(data: dict, filename: str):
    fixtures_dir = Path("tests/fixtures/api")
    fixtures_dir.mkdir(parents=True, exist_ok=True)

    path = fixtures_dir / filename

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def collect_responses(url: str, headless: bool, save_fixtures: bool = False) -> list:
    storage_path = "storage_state.json"
    responses = []

    logger.info("Collecting API responses from %s", url)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=headless)

        context = (
            browser.new_context(storage_state=storage_path)
            if os.path.exists(storage_path)
            else browser.new_context()
        )

        page = context.new_page()

        apply_stealth(page)

        def handle_response(response):
            try:
                if (
                    ("api/v2/rooms/tasks" in response.url
                     or "api/v2/rooms/details" in response.url)
                ):
                    logger.info("API response: %s -> %s", response.url, response.status)
                    
                    data = response.json()

                    responses.append({
                        "url": response.url,
                        "status": response.status,
                        "data": data
                    })

                    if save_fixtures:
                        if "api/v2/rooms/details" in response.url:
                            dump_response_fixture(data, "room_details_raw.json")

                        if "api/v2/rooms/tasks" in response.url:
                            dump_response_fixture(data, "room_tasks_raw.json")

                    logger.info("Captured API response: %s", response.url)

            except Exception:
                logger.exception("Failed to parse API response JSON")
                pass

        # Attach listener BEFORE navigation
        page.on("response", handle_response)

        logger.info("Navigating to room page")
        page.goto(url, timeout=60000)

        # Give time for async API calls to complete
        page.wait_for_timeout(10000)

        browser.close()

        logger.info("Collected %d API responses", len(responses))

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

        logger.info("Extracted room details: %s", inner.get("title", ""))

        return {
            "room_name": inner.get("title", ""),
            "difficulty": inner.get("difficulty"),
            "topic": inner.get("type"),
            "summary": inner.get("description"),
            "hero_image": inner.get("headerImage"),
            "icon": inner.get("imageURL"),
            "code": inner.get("code"),
        }

    logger.warning("No room details found in responses")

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

        logger.info("Extracted %d tasks", len(data.get("data", [])))

        return data

    logger.warning("No valid task data found")

    return {}


def fetch_room_data(url: str, headless: bool, save_fixtures: bool = False) -> dict:
    logger.info("Fetching room data")

    responses = collect_responses(url, headless, save_fixtures)
    
    if not is_session_valid(responses):
        logger.error("TryHackMe session expired")
        raise RuntimeError("Session expired")

    details = extract_room_details(responses)
    tasks = extract_room_tasks(responses)

    logger.info("Room extraction complete")

    return {
        "room_name": details.get("room_name", ""),
        "tasks": tasks,
        "details": details
    }


def extract_room(url: str, headless: bool, save_fixtures: bool = False) -> dict:
    if not is_valid_url(url):
        logger.error("Invalid room URL: %s", url)
        raise ValueError("Invalid URL")

    logger.info("Starting room extraction: %s", url)

    return fetch_room_data(url, headless, save_fixtures)
    
