from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
from bs4 import BeautifulSoup


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def fetch_page(url: str, headless: bool) -> str:
    _ = url, headless
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        page.goto(url)
        page.wait_for_load_state("networkidle")

        content = page.content()

        browser.close()

        return content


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

    html = fetch_page(url, headless)
    
    return parse_dom(html)
