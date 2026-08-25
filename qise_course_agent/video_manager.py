"""Natural video playback monitoring. Never seeks or changes playback position."""
import time
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from . import config, selectors


class VideoManager:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

    def wait_for_natural_completion(self) -> bool:
        video = None
        for candidate in selectors.VIDEO:
            locator = self.page.locator(candidate)
            if locator.count():
                video = locator.first
                break
        if video is None:
            raise RuntimeError("Video element not found; update selectors.py.")
        if video.is_visible():
            for candidate in selectors.PLAY_BUTTON:
                button = self.page.locator(candidate)
                if button.count() and button.first.is_enabled():
                    button.first.click()
                    break
        self.logger.info("Video playback started; waiting for natural completion")
        last_progress = -1.0
        while True:
            state = video.evaluate(
                """(element) => ({ended: element.ended, paused: element.paused,
                currentTime: element.currentTime, duration: element.duration,
                error: element.error ? element.error.message : null})"""
            )
            if state["error"]:
                raise RuntimeError(f"Media error: {state['error']}")
            if state["ended"]:
                self.logger.info("Video reached natural end")
                return True
            if state["duration"] and state["currentTime"] > last_progress:
                last_progress = state["currentTime"]
            elif state["paused"] and last_progress >= 0:
                raise RuntimeError("Video stopped before natural completion.")
            time.sleep(config.VIDEO_CHECK_INTERVAL)