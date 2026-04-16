def format_output(data, format):
    _ = format
    lines = [f"#+TITLE: {data['room_name']}", ""]

    for task in data["tasks"]:
        lines.append("")
        lines.append(f"* {task['title']}")

        if task["description"]:
            lines.append(task["description"])

        for q in task["questions"]:
            lines.append("")
            lines.append(f"** {q['question']}")
            lines.append("*** Answer")
            lines.append("*** Notes")

    return "\n".join(lines)

