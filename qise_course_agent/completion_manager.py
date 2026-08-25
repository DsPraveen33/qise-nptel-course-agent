"""Completion action and explicit website-state verification."""
from playwright.sync_api import Page

from . import selectors
from .models import Lesson


class CompletionManager:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

    def confirm(self, lesson: Lesson) -> bool:
        button = None
        for candidate in selectors.COMPLETE_BUTTON:
            locator = self.page.locator(candidate)
            if locator.count():
                button = locator.first
                break
        if button is None or not button.is_enabled():
            raise RuntimeError("Completion action is not available.")
        before_url = self.page.url
        button.click()
        self.page.wait_for_timeout(1500)
        next_loaded = any(self.page.locator(candidate).count() > 0 for candidate in selectors.NEXT_LESSON)
        changed_url = self.page.url != before_url
        explicit_confirmation = any(
            self.page.get_by_text(text, exact=False).count() > 0
            for text in ("Completed", "Lesson complete", "Course complete")
        )
        confirmed = next_loaded or changed_url or explicit_confirmation
        if not confirmed:
            raise RuntimeError("Website did not confirm completion or load the next lesson.")
        self.logger.info("Lesson %s confirmed by website", lesson.number)
        return True