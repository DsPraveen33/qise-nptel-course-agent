"""Domain models used by the course state machine."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class AgentState(str, Enum):
    STARTING = "starting"
    LOGIN_REQUIRED = "login_required"
    READY = "ready"
    DETECTING_LESSON = "detecting_lesson"
    LOADING_LESSON = "loading_lesson"
    STARTING_VIDEO = "starting_video"
    PLAYING_VIDEO = "playing_video"
    VIDEO_COMPLETED = "video_completed"
    WAITING_FOR_COMPLETION = "waiting_for_completion"
    COMPLETING_LESSON = "completing_lesson"
    VERIFYING_COMPLETION = "verifying_completion"
    LOADING_NEXT_LESSON = "loading_next_lesson"
    PAUSED_MANUAL_ACTION = "paused_manual_action"
    COURSE_COMPLETED = "course_completed"
    STOPPED = "stopped"


@dataclass
class Lesson:
    number: int
    title: str = ""
    chapter: str = ""
    url: str = ""
    completed: bool = False


@dataclass
class ProgressState:
    total_lessons: int = 0
    last_confirmed_lesson: int = 0
    completed_lessons: list[int] = field(default_factory=list)
    current_lesson: int = 1
    status: str = "not_started"
    last_url: str = ""
    updated_at: str = ""

    def confirm(self, lesson_number: int, total_lessons: int, url: str) -> None:
        if lesson_number not in self.completed_lessons:
            self.completed_lessons.append(lesson_number)
        self.completed_lessons.sort()
        self.last_confirmed_lesson = max(self.last_confirmed_lesson, lesson_number)
        self.current_lesson = lesson_number + 1
        self.total_lessons = total_lessons
        self.last_url = url
        self.status = "running"
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def validate(self) -> None:
        if self.total_lessons < 0 or self.current_lesson < 1:
            raise ValueError("Progress contains invalid lesson counts.")
        if any(item < 1 or (self.total_lessons and item > self.total_lessons) for item in self.completed_lessons):
            raise ValueError("Progress contains an invalid lesson number.")
        self.completed_lessons = sorted(set(self.completed_lessons))


@dataclass
class ErrorRecord:
    lesson_number: int
    error_type: str
    message: str
    url: str
    retry_count: int
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def as_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()