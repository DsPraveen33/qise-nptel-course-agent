"""Configurable QISe selector candidates.

These are intentionally conservative candidates, not claims about the live QISe DOM.
Run `python main.py --debug-selectors` locally and update this file after inspecting
the actual page. Prefer roles, labels, and stable data attributes over CSS classes.
"""

LOGIN_INDICATORS = ("text=Log in", "text=Login", "[data-testid='login']")
COURSE_CONTAINERS = ("main", "[data-testid='course']", "[role='main']")
LESSON_ITEMS = ("[data-lesson-number]", "[data-testid='lesson-item']", "nav a")
CURRENT_LESSON = ("[aria-current='step']", "[aria-current='page']", "[data-current='true']")
LESSON_TITLE = ("h1", "[data-testid='lesson-title']", "[data-lesson-title]")
VIDEO = ("video", "[data-testid='video']")
PLAY_BUTTON = ("button[aria-label*='Play']", "button:has-text('Play')")
COMPLETE_BUTTON = (
    "button:has-text('Complete and Continue')",
    "button:has-text('Complete & Continue')",
    "[data-testid='complete-and-continue']",
)
NEXT_LESSON = ("[data-testid='next-lesson']", "a:has-text('Next lesson')")
QUIZ = ("[data-testid='quiz']", "text=Quiz", "text=Assessment")
CAPTCHA = ("iframe[title*='CAPTCHA']", "[data-testid='captcha']", "text=Verify you are human")
LOGIN_EXPIRATION = ("text=Session expired", "text=Sign in to continue")
ERROR_PAGE = ("text=Something went wrong", "text=Service unavailable")