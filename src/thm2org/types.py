from typing import TypedDict, List


class QuestionDict(TypedDict):
    question: str
    answer: str | None
    hint: str | None


class TaskDict(TypedDict):
    title: str
    description: str
    questions: List[QuestionDict]
    images: list[str]
    local_images: list[str]


class RoomDict(TypedDict):
    room_name: str
    tasks: List[TaskDict]
    path: str | None
    topic: str | None
    difficulty: str | None
    summary: str
    code: str
    hero_image: str | None
    icon: str | None
