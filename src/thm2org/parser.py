import re
from html import unescape


def normalize_optional(text: str | None) -> str | None:
    if not text:
        return None

    text = strip_html(text)

    return text if text else None


def strip_html(text: str | None) -> str:
    if not text:
        return ""

    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"</p>", "\n", text)

    text = re.sub(r"<[^>]+>", "", text)

    text = unescape(text)

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n+", "\n", text)

    return text.strip()


def parse_api(raw: dict) -> dict:
    tasks = []

    for task in raw.get("data", []):
        questions = []
        
        for q in task.get("questions", []):
            progress = q.get("progress") or {}

            hint = normalize_optional(q.get("hint"))

            questions.append({
                "question": strip_html(q.get("question", "")),
                "answer": progress.get("submission"),
                "hint": hint
            })

        tasks.append({
            "title": task.get("title", ""),
            "description": strip_html(task.get("description", "")),
            "questions": questions
        })

    return {
        "room_name": raw.get("name", ""),
        "tasks": tasks
    }
