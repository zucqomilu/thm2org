import logging
import re
from html import unescape
from thm2org.types import RoomDict


logger = logging.getLogger(__name__)


def normalize_optional(text: str | None) -> str | None:
    if not text:
        return None

    text = strip_html(text)

    return text if text else None


def strip_html(text: str | None) -> str:
    if text is None:
        return ""

    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"</p>", "\n", text)

    text = re.sub(r"<[^>]+>", "", text)

    text = unescape(text)

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n+", "\n", text)

    text = re.sub(r"</li>", "\n", text)
    text = re.sub(r"<li>", "- ", text)

    text = re.sub(r"<h[1-6][^>]*>", "\n", text)
    text = re.sub(r"</h[1-6]>", "\n", text)

    return text.strip()


def extract_image_urls(html: str | None) -> list[str]:
    if not html:
        return []

    urls = re.findall(
        r'<img[^>]+src=["\']([^"\']+)["\']',
        html,
        re.IGNORECASE
    )

    return [
        url for url in urls
        if url.startswith("http://") or url.startswith("https://")
    ]


def parse_api(raw: dict) -> RoomDict:
    logger.info("Parsing API response")
    
    tasks = []

    data = raw.get("tasks", {})

    if isinstance(data, dict):
        data = data.get("data", [])

    if not isinstance(data, list):
        logger.warning("Data list missing or invalid")
        data = []

    logger.info("Found %d raw tasks", len(data))

    room_name = raw.get("room_name")
    if not isinstance(room_name, str):
        logger.warning("Room name missing or invalid")
        room_name = ""

    logger.info("Parsing room: %s", room_name)

    details = raw.get("details", {})

    difficulty_map = {
        "info": "Introductory / Info",
        "easy": "Easy",
        "medium": "Medium",
        "hard": "Hard",
    }

    topic_map = {
        "walkthrough": "Introduction / Walkthrough",
        "challenge": "Challenge",
    }

    difficulty = difficulty_map.get(
        (details.get("difficulty") or "").lower(),
        details.get("difficulty")
    )

    topic = topic_map.get(
        (details.get("topic") or "").lower(),
        details.get("topic")
    )
    
    for task in data:
        if not isinstance(task, dict):
            logger.warning("Skipping invalid task entry")
            continue

        questions_raw = task.get("questions", [])
        if not isinstance(questions_raw, list):
            questions_raw = []

        questions = []
        
        for q in questions_raw:
            if not isinstance(q, dict):
                logger.warning("Skipping invalid question entry")
                continue
            
            progress = q.get("progress") or {}

            hint = normalize_optional(q.get("hint"))

            questions.append({
                "question": strip_html(q.get("question", "")),
                "answer": progress.get("submission") or None,
                "hint": hint
            })

        title = task.get("title")
        if not isinstance(title, str):
            title = ""

        description_html = task.get("description", "")

        images = extract_image_urls(description_html)

        tasks.append({
            "title": title,
            "description": strip_html(task.get("description", "")),
            "questions": questions,
            "images": images,
        })

        logger.info("Parsed task: %s", title)

    logger.info("Finished parsing %d tasks", len(tasks))

    return {
        "room_name": room_name,
        "tasks": tasks,
        "path": None,
        "topic": topic,
        "difficulty": difficulty,
        "summary": details.get("summary", ""),
        "code": details.get("code", ""),
        "hero_image": details.get("hero_image", ""),
        "icon": details.get("icon", "")
    }
