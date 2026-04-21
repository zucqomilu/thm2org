def parse_api(raw: dict) -> dict:
    tasks = []

    for t in raw.get("data", []):
        questions = []
        
        for q in t.get("questions", []):
            questions.append({
                "question": q.get("question", ""),
                "answer": q.get("progress", {}).get("submission"),
                "hint": q.get("hint")
            })

        tasks.append({
            "title": t.get("title", ""),
            "description": t.get("description", ""),
            "questions": questions
        })

    return {
        "room_name": raw.get("name", ""),
        "tasks": tasks
    }
