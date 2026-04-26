from playwright.sync_api import sync_playwright


def is_session_valid(responses: list) -> bool:
    for res in responses:
        if "api/v2/rooms/tasks" not in res.url:
            continue

        if res.status in (401, 403):
            return False

        if res.status == 200:
            try:
                data = res.json()
                if isinstance(data, dict) and "data" in data:
                    return True
            except Exception:
                return False

    return False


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
