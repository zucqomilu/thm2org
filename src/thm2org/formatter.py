import logging
from thm2org.types import RoomDict


logger = logging.getLogger(__name__)


AUTHOR = "Jonathan Sanfer"
OPTIONS = "toc:nil num:nil"


def format_output(room: RoomDict) -> str:
    room_name = room.get("room_name", "")
    hero_image = room.get("hero_image", "")
    icon = room.get("icon", "")
    path = room.get("path", "")
    topic = room.get("topic", "")
    difficulty = room.get("difficulty", "")
    code = room.get("code", "")
    url = f"https://tryhackme.com/room/{code}"
    lines = []

    logger.info("Formatting room: %s", room_name)

    lines.append(f"#+TITLE: {room_name}")
    lines.append(f"#+AUTHOR: {AUTHOR}")
    lines.append(f"#+OPTIONS: {OPTIONS}")
    lines.append("")
    
    lines.append(f"#+CAPTION: The official room banner for {room_name}. Image Credit: TryHackMe.")
    lines.append("#+ATTR_MARKDOWN: :alt ALT_TEXT_HERE")
    lines.append(f"[[./{hero_image}]]")
    lines.append("")

    lines.append("* Introduction")
    lines.append(f'Welcome to my walkthrough of the room *{room_name}*!')
    lines.append("")
    lines.append("In my previous article, I provided a detailed walkthrough of the room *PREVIOUS_ROOM_NAME*.")
    lines.append("")
    lines.append("In this room, we explore core concepts and complete practical exercises.")
    lines.append("")

    lines.append("#+CAPTION: The official room banner for *PREVIOUS_ROOM_NAME*. Image Credit: TryHackMe.")
    lines.append("#+ATTR_MARKDOWN: :alt ALT_TEXT_HERE")
    lines.append("")

    lines.append("** What we will cover")
    lines.append("- Key concepts explained in the room")
    lines.append("- Practical exercises and attack techniques")
    lines.append("- Answers to the room questions")
    lines.append("")

    lines.append("* Room Information")
    lines.append("Before we dive into the tasks, here is a quick overview of the room details.")
    lines.append("")

    lines.append(f"- *Room Name:* {room_name}")
    lines.append(f"- *Path:* {path}")
    lines.append("- *Module:* ")
    lines.append(f"- *Topic:* {topic}")
    lines.append(f"- *Difficulty:* {difficulty}")
    lines.append(f"- *Room Link:* [[{url}][TryHackMe - {room_name}]]")
    lines.append("")

    logger.info("Formatting %d tasks", len(room.get("tasks", [])))

    for i, task in enumerate(room.get("tasks", []), start=1):
        logger.info("Formatting task: %s", task.get("title", ""))

        lines.append(f"* Task {i}: {task.get('title', '')}")

        for image in task.get("local_images", []):
            lines.append(f"[[file:{image}]]")
            lines.append("")
            
        desc = task.get("description", "")
        if desc:
            lines.append(desc)
            lines.append("")

        questions = task.get("questions", [])

        logger.info("Formatting %d questions", len(questions))

        if questions:
            lines.append("** Questions and Answers")
            lines.append("")

        for q in questions:
            question = q.get("question", "")
            answer = q.get("answer")
            hint = q.get("hint")
            
            lines.append(f"> {question}")
            lines.append("")

            if answer:
                lines.append("*Answer:*")
                lines.append("#+BEGIN_EXAMPLE")
                lines.append(answer)
                lines.append("#+END_EXAMPLE")
            if hint:
                lines.append(f"- Hint   :: {hint}")

            lines.append("")

    lines.append("* Summary & Key Takeaways")
    lines.append("")
    lines.append("** Key lessons:")
    lines.append("")
    lines.append(f"#+CAPTION: {room_name}: Room Complete.")
    lines.append("#+ATTR_MARKDOWN: :alt ALT_TEXT_HERE")
    lines.append(f"[[./{icon}]]")
    lines.append("")

    logger.info("Finished formatting room: %s", room_name)

    return "\n".join(lines).strip()
