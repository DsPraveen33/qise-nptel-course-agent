"""Command-line entry point for safe, UI-only course navigation."""
import argparse
import time

from . import config, selectors
from .browser_manager import BrowserManager
from .completion_manager import CompletionManager
from .lesson_manager import LessonManager
from .logger import create_logger
from .models import AgentState
from .progress_manager import ProgressManager
from .recovery_manager import RecoveryManager
from .video_manager import VideoManager


def selector_debug(browser: BrowserManager, logger) -> None:
    page = browser.page
    if not page:
        return
    logger.info("URL: %s", page.url)
    logger.info("Title: %s", page.title())
    logger.info("Buttons: %s", page.locator("button").all_inner_texts())
    logger.info("Links: %s", page.locator("a").all_inner_texts()[:50])
    logger.info("Videos: %s", page.locator("video").count())
    logger.info("Candidate lesson elements: %s", page.locator(", ".join(selectors.LESSON_ITEMS)).count())


def run(debug_selectors: bool = False) -> None:
    if config.COURSE_URL == "YOUR_COURSE_URL":
        raise ValueError("Set COURSE_URL in qise_course_agent/config.py before running.")
    logger = create_logger(config.LOG_DIR)
    progress_manager = ProgressManager(config.PROGRESS_FILE)
    state = progress_manager.load()
    if state.last_confirmed_lesson:
        choice = input(f"Previous progress found through Lesson {state.last_confirmed_lesson}. Resume? [Y]es/[R]estart/[Q]uit: ").strip().lower()
        if choice == "q":
            return
        if choice == "r":
            if input("Type RESET to confirm: ").strip() == "RESET":
                state = type(state)()
            else:
                return
    browser = BrowserManager(logger)
    try:
        browser.start()
        browser.ensure_login()
        if debug_selectors:
            selector_debug(browser, logger)
            return
        recovery = RecoveryManager(browser, progress_manager, state, logger)
        lessons = LessonManager(browser.page, logger)
        video = VideoManager(browser.page, logger)
        completion = CompletionManager(browser.page, logger)
        started = time.monotonic()
        while time.monotonic() - started < config.MAX_SESSION_TIME:
            current = lessons.current()
            if current.number in state.completed_lessons:
                state.current_lesson = current.number + 1
                progress_manager.save(state)
                continue
            for attempt in range(config.MAX_RETRIES):
                try:
                    state.status = AgentState.PLAYING_VIDEO.value
                    video.wait_for_natural_completion()
                    state.status = AgentState.VERIFYING_COMPLETION.value
                    completion.confirm(current)
                    state.confirm(current.number, max(len(lessons.discover()), state.total_lessons, config.EXPECTED_TOTAL_LESSONS), browser.page.url)
                    progress_manager.save(state)
                    browser.screenshot(config.SCREENSHOT_DIR / "lessons" / f"lesson_{current.number:03d}.png")
                    break
                except Exception as error:
                    recovery.record(error, current.number, attempt + 1)
                    if attempt + 1 < config.MAX_RETRIES:
                        recovery.retry_delay(attempt)
                    elif recovery.pause(str(error), current.number) == "q":
                        return
            if state.total_lessons and len(state.completed_lessons) >= state.total_lessons:
                state.status = AgentState.COURSE_COMPLETED.value
                progress_manager.save(state)
                print("COURSE COMPLETION FINISHED")
                return
        state.status = "session_limit_reached"
        progress_manager.save(state)
        print("Session time limit reached. Confirmed progress has been saved.")
    except KeyboardInterrupt:
        logger.info("Safe shutdown requested by user")
        state.status = AgentState.STOPPED.value
        progress_manager.save(state)
    finally:
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Safe UI-only course automation agent")
    parser.add_argument("--debug-selectors", action="store_true", help="Print page elements for local selector calibration")
    run(parser.parse_args().debug_selectors)