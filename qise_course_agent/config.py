"""Configuration for the local course automation runner."""
from pathlib import Path

COURSE_URL = "YOUR_COURSE_URL"
EXPECTED_TOTAL_LESSONS = 76
HEADLESS = False
DEBUG_MODE = True
MAX_RETRIES = 3
RETRY_DELAYS = [10, 20, 40]
PAGE_TIMEOUT = 30_000
VIDEO_CHECK_INTERVAL = 5
MAX_SESSION_TIME = 8 * 60 * 60
PERSISTENT_PROFILE = True

ROOT = Path(__file__).resolve().parent
PROGRESS_FILE = ROOT / "progress.json"
LOG_DIR = ROOT / "logs"
SCREENSHOT_DIR = ROOT / "screenshots"
PROFILE_DIR = ROOT / "browser_profile"