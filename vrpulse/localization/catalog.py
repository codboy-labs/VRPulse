"""Strict bilingual (RU/EN) translation catalog with PyInstaller _MEIPASS support."""

from __future__ import annotations

import json
import sys
from pathlib import Path


SUPPORTED_LANGUAGES = ("ru", "en")


def _default_translations_dir() -> Path:
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        candidate = Path(bundle_root) / "vrpulse" / "localization" / "translations"
        if candidate.is_dir():
            return candidate
    return Path(__file__).with_name("translations")


class TranslationCatalog:
    def __init__(self, translations_dir: Path | str | None = None) -> None:
        self.translations_dir = Path(translations_dir or _default_translations_dir())
        self._catalogs = {
            lang: json.loads((self.translations_dir / f"{lang}.json").read_text(encoding="utf-8"))
            for lang in SUPPORTED_LANGUAGES
        }
        ru_keys = set(self._catalogs["ru"])
        en_keys = set(self._catalogs["en"])
        if ru_keys != en_keys:
            diff = sorted(ru_keys.symmetric_difference(en_keys))
            raise ValueError(f"Mismatched RU/EN translation keys: {diff}")

    def text(self, language: str, key: str, **kwargs: object) -> str:
        if language not in self._catalogs:
            raise ValueError(f"Unsupported language: {language}")
        template = self._catalogs[language][key]
        return template.format(**kwargs) if kwargs else template

    def keys(self) -> frozenset[str]:
        return frozenset(self._catalogs["ru"])
