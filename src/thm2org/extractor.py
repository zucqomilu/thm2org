import os
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from thm2org.parser import parse_api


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


def fetch_page(url: str, headless: bool) -> str:
    _ = headless
    storage_path = "storage_state.json"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # IMPORTANT: visible

        context = browser.new_context(storage_state=storage_path)
        page = context.new_page()

        def log_response(response):
            if "api" in response.url:
                print(response.url)

        page.on("response", log_response)

        page.goto(url)
        page.wait_for_timeout(10000)  # give it time

        input("Press ENTER after page fully loads...")

        browser.close()

        return ""


def fetch_room_data(url: str, headless: bool) -> dict:
    storage_path = "storage_state.json"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)

        if os.path.exists(storage_path):
            context = browser.new_context(storage_state=storage_path)
        else:
            context = browser.new_context()

        page = context.new_page()

        data = {}

        def handle_response(response):
            nonlocal data
            if "api/v2/rooms/tasks" in response.url and response.status == 200:
                try:
                    data = response.json()
                except:
                    data = {}

        page.on("response", handle_response)

        page.goto(url, timeout=60000)

        page.wait_for_timeout(5000)

        browser.close()

    return data


def parse_dom(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    room_title = soup.find("h1")

    tasks = []
    for task_el in soup.select(".task"):
        title = task_el.find("h2")

        questions = []
        for q in task_el.select(".question"):
            questions.append({"question": q.text.strip()})

        tasks.append({
            "title": title.text.strip() if title else "",
            "description": "",
            "questions": questions
        })

    return {
        "room_name": room_title.text.strip() if room_title else "",
        "tasks": tasks
    }


def extract_room(url: str, headless: bool) -> dict:
    _ = headless
    if not is_valid_url(url):
        raise ValueError("Invalid URL")

    raw_data = fetch_room_data(url, headless)
    
    return parse_api(raw_data)
