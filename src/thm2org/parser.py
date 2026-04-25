import re
from html import unescape


def strip_html(text: str) -> str:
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
            
            questions.append({
                "question": strip_html(q.get("question", "")),
                "answer": progress.get("submission"),
                "hint": strip_html(q.get("hint")) if q.get("hint") else None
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
