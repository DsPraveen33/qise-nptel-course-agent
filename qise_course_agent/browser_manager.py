"""Visible Chromium lifecycle and manual-login handling."""
from pathlib import Path
from playwright.sync_api import BrowserContext, Page, Playwright, TimeoutError as PlaywrightTimeoutError, sync_playwright

from . import config, selectors


class BrowserManager:
    def __init__(self, logger):
        self.logger = logger
        self.playwright: Playwright | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None

    def start(self) -> Page:
        self.playwright = sync_playwright().start()
        if config.PERSISTENT_PROFILE:
            self.context = self.playwright.chromium.launch_persistent_context(
                str(config.PROFILE_DIR), headless=config.HEADLESS, timeout=config.PAGE_TIMEOUT
            )
        else:
            browser = self.playwright.chromium.launch(headless=config.HEADLESS)
            self.context = browser.new_context()
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        self.page.set_default_timeout(config.PAGE_TIMEOUT)
        self.page.goto(config.COURSE_URL, wait_until="domcontentloaded")
        return self.page

    def has_any(self, candidates: tuple[str, ...]) -> bool:
        if not self.page:
            return False
        return any(self.page.locator(candidate).count() > 0 for candidate in candidates)

    def ensure_login(self) -> None:
        if not self.has_any(selectors.LOGIN_INDICATORS):
            self.logger.info("Login detected")
            return
        print("\nLOGIN REQUIRED\nPlease log in manually in the visible browser.\nPress ENTER here after login.\n")
        input()
        if self.has_any(selectors.LOGIN_INDICATORS):
            raise RuntimeError("Login was not verified after manual intervention.")

    def screenshot(self, path: Path) -> None:
        if self.page:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(path), full_page=True)

    def close(self) -> None:
        if self.context:
            self.context.close()
        if self.playwright:
            self.playwright.stop()