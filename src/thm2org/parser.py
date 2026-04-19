def parse_api(raw: dict) -> dict:
    tasks = []

    for t in raw.get("tasks", []):
        questions = []
        for q in t.get("questions", []):
            questions.append({
                "question": q.get("question", ""),
                "answer": None
            })

        tasks.append({
            "title": t.get("title", ""),
            "description": t.get("description", ""),
            "questions": questions,
            "hints": t.get("hints", [])
        })

    return {
        "room_name": raw.get("name", ""),
        "tasks": tasks
    }
