# QISe Course Learning Agent

This is the local Windows-side runner for the Studyloop workspace. It uses only visible Chromium UI interactions and intentionally pauses for login, CAPTCHA, quizzes, unknown page states, and selector drift.

## Setup

From the project root:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r qise_course_agent\requirements.txt
python -m playwright install chromium
```

Set `COURSE_URL` in `config.py`, then inspect the live DOM before running:

```powershell
python -m qise_course_agent.main --debug-selectors
```

Update the candidate lists in `selectors.py` only after checking the actual QISe page. Then run:

```powershell
python -m qise_course_agent.main
```

The browser is visible by default. Login is always manual. The runner never seeks, changes `currentTime`, fakes watch time, bypasses CAPTCHA/DRM, answers assessments, calls hidden APIs, or marks a lesson complete without website confirmation.

Progress is stored atomically in `progress.json`; logs are written to `logs/agent.log` and screenshots to `screenshots/`.