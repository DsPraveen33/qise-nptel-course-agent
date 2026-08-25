"""Lesson discovery using semantic, configurable selectors."""
import re
from playwright.sync_api import Page

from . import config, selectors
from .models import Lesson


class LessonManager:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

    def discover(self) -> list[Lesson]:
        lessons: list[Lesson] = []
        for candidate in selectors.LESSON_ITEMS:
            locator = self.page.locator(candidate)
            for index in range(min(locator.count(), config.EXPECTED_TOTAL_LESSONS * 2)):
                item = locator.nth(index)
                text = item.inner_text().strip()
                match = re.search(r"\b(\d{1,3})\b", text)
                if match:
                    number = int(match.group(1))
                    if not any(existing.number == number for existing in lessons):
                        lessons.append(Lesson(number=number, title=text, url=item.get_attribute("href") or ""))
            if lessons:
                break
        lessons.sort(key=lambda lesson: lesson.number)
        self.logger.info("Discovered %d lesson candidates", len(lessons))
        return lessons

    def current(self) -> Lesson:
        for candidate in selectors.CURRENT_LESSON:
            locator = self.page.locator(candidate)
            if locator.count():
                text = locator.first.inner_text().strip()
                match = re.search(r"\b(\d{1,3})\b", text)
                if match:
                    return Lesson(number=int(match.group(1)), title=text, url=self.page.url)
        raise RuntimeError("Current lesson could not be identified; update selectors.py.")