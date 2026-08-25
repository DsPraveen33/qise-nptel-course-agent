---
name: Course automation safety
description: Durable constraints for the course-learning product's browser automation and progress model.
---

The automation must remain observable and conservative: manual login, CAPTCHA and quiz handling, configurable selectors, natural playback only, and explicit website confirmation before a lesson is counted complete.

**Why:** The live course DOM is not available during product development, and the user's requirements prohibit guessing selectors or fabricating watch/completion state.

**How to apply:** Keep the UI honest about selector readiness, pause before unknown actions, and preserve confirmed progress independently from in-progress lesson state.