from thm2org.types import RoomDict


def format_output(room: RoomDict) -> str:
    room_name = room.get("room_name", "")
    lines = [f"#+TITLE: {room_name}", ""]

    for task in room.get("tasks", []):
        lines.append(f"* Task: {task.get('title', '')}")

        desc = task.get("description", "")
        if desc:
            lines.append(desc)
            lines.append("")

        for q in task.get("questions", []):
            lines.append("** Question")
            lines.append(q.get("question", ""))
        
            answer = q.get("answer")
            hint = q.get("hint")

            if answer:
                lines.append(f"- Answer :: {answer}")
            if hint:
                lines.append(f"- Hint   :: {hint}")

            lines.append("")

    return "\n".join(lines).strip()
