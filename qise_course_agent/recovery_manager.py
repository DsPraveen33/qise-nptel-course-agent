"""Error classification, screenshots, and manual intervention pauses."""
import time
from pathlib import Path

from . import config, selectors
from .models import ErrorRecord


class RecoveryManager:
    def __init__(self, browser, progress_manager, state, logger):
        self.browser = browser
        self.progress_manager = progress_manager
        self.state = state
        self.logger = logger

    def pause(self, reason: str, lesson_number: int) -> str:
        self.state.status = "paused"
        self.progress_manager.save(self.state)
        print(f"\nAUTOMATION PAUSED\nLesson: {lesson_number}\nReason: {reason}\nPress ENTER to retry, or Q to quit.\n")
        return input().strip().lower()

    def record(self, error: Exception, lesson_number: int, retry_count: int) -> ErrorRecord:
        path = config.SCREENSHOT_DIR / "errors" / f"error_lesson_{lesson_number:03d}.png"
        self.browser.screenshot(path)
        record = ErrorRecord(lesson_number, type(error).__name__, str(error), self.browser.page.url if self.browser.page else "", retry_count)
        self.logger.error("%s", record.as_dict())
        return record

    def retry_delay(self, attempt: int) -> None:
        time.sleep(config.RETRY_DELAYS[min(attempt, len(config.RETRY_DELAYS) - 1)])