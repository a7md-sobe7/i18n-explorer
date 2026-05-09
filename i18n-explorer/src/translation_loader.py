"""Helpers for loading gettext translation catalogs."""
from __future__ import annotations

import gettext
from pathlib import Path
from typing import Iterable


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def locale_directory() -> Path:
    return project_root() / "locales"


def language_candidates(locale_code: str) -> list[str]:
    """Return gettext language fallbacks such as ['ar_EG', 'ar', 'en']."""
    normalized = locale_code.replace("-", "_")
    base = normalized.split("_")[0]
    candidates = [normalized]
    if base not in candidates:
        candidates.append(base)
    if "en" not in candidates:
        candidates.append("en")
    return candidates


def load_translator(locale_code: str, domain: str = "messages") -> gettext.NullTranslations:
    """Load a compiled .mo catalog, falling back to English and then identity strings."""
    localedir = str(locale_directory())
    for language in language_candidates(locale_code):
        try:
            return gettext.translation(domain=domain, localedir=localedir, languages=[language], fallback=False)
        except FileNotFoundError:
            continue
    return gettext.NullTranslations()


def list_available_languages() -> list[str]:
    root = locale_directory()
    if not root.exists():
        return []
    return sorted(p.name for p in root.iterdir() if p.is_dir())
