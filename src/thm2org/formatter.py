from thm2org.types import RoomDict


AUTHOR = "Jonathan Sanfer"
OPTIONS = "toc:nil num:nil"


def format_output(room: RoomDict) -> str:
    room_name = room.get("room_name", "")
    
    lines = [f"#+TITLE: {room_name}"]
    lines.append(f"#+AUTHOR: {AUTHOR}")
    lines.append(f"#+OPTIONS: {OPTIONS}")
    lines.append("")

    lines.append("* Introduction")
    lines.append(f'Welcome to my walkthrough of the room "{room_name}"!')
    lines.append("")
    lines.append("In this room, we explore core concepts and complete practical exercises.")
    lines.append("")

    lines.append("** What we will cover")
    lines.append("- Key concepts explained in the room")
    lines.append("- Practical exercises and attack techniques")
    lines.append("- Answers to the room questions")
    lines.append("")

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
