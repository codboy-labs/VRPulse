"""User settings and persistent configuration for VRPulse."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


SUPPORTED_LANGUAGES = ("ru", "en")


def default_settings_path() -> Path:
    if os.name == "nt":
        root = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "VRPulse" / "settings.json"


class SettingsStore:
    """Thread-safe atomic reader/writer for VRPulse user preferences."""

    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else default_settings_path()

    def load(self) -> dict[str, Any]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"language": "ru", "custom_hogs": []}
        if not isinstance(data, dict):
            return {"language": "ru", "custom_hogs": []}
        if data.get("language") not in SUPPORTED_LANGUAGES:
            data["language"] = "ru"
        if not isinstance(data.get("custom_hogs"), list):
            data["custom_hogs"] = []
        return data

    def save_language(self, language: str) -> None:
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")
        data = self.load()
        data["language"] = language
        self._write(data)

    def save_previous_power_guid(self, guid: str) -> None:
        data = self.load()
        data["previous_power_guid"] = guid.strip()
        self._write(data)

    def _write(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
                temp_path = Path(handle.name)
            os.replace(temp_path, self.path)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
