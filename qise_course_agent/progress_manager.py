"""Atomic progress persistence with corruption protection."""
import json
import shutil
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .models import ProgressState


class ProgressManager:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> ProgressState:
        if not self.path.exists() or not self.path.read_text(encoding="utf-8").strip():
            return ProgressState()
        try:
            state = ProgressState(**json.loads(self.path.read_text(encoding="utf-8")))
            state.validate()
            return state
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            backup = self.path.with_name(
                f"{self.path.stem}.corrupt-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}{self.path.suffix}"
            )
            shutil.copy2(self.path, backup)
            raise ValueError(f"Progress file is corrupt; backup created at {backup}: {exc}") from exc

    def save(self, state: ProgressState) -> None:
        state.validate()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(asdict(state), indent=2), encoding="utf-8")
        temporary.replace(self.path)