"""Core i18n/l10n engine using Babel for locale metadata and gettext for translations."""
from __future__ import annotations

from babel import Locale
from .translation_loader import load_translator


class LocaleEngine:
    def __init__(self, locale_code: str):
        self.locale_code = locale_code.replace("-", "_")
        self.language_code = self.locale_code.split("_")[0]
        self.babel_locale = Locale.parse(self.locale_code)
        self.translator = self._load_translator()

    def _load_translator(self):
        return load_translator(self.locale_code)

    def translate(self, text: str) -> str:
        return self.translator.gettext(text)

    def gettext(self, text: str) -> str:
        return self.translate(text)

    def get_text_direction(self) -> str:
        rtl_languages = {"ar", "fa", "he", "ur"}
        return "rtl" if self.language_code in rtl_languages else "ltr"

    def get_text_alignment(self) -> str:
        return "right" if self.get_text_direction() == "rtl" else "left"

    def get_locale_display_name(self) -> str:
        try:
            return str(self.babel_locale.get_display_name(self.locale_code))
        except Exception:
            return str(self.babel_locale.display_name)

    def get_english_display_name(self) -> str:
        try:
            return str(self.babel_locale.get_display_name("en"))
        except Exception:
            return self.locale_code
