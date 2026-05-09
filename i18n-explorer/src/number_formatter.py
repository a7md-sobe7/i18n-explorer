"""Number, currency, percentage, and separator formatting with Babel."""
from __future__ import annotations

from babel import Locale
from babel.numbers import format_currency, format_decimal, format_percent, get_currency_symbol

ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def localize_digits(text: str, locale_code: str) -> str:
    lang = locale_code.split("_")[0]
    if lang == "ar":
        return text.translate(ARABIC_DIGITS)
    if lang == "fa":
        return text.translate(PERSIAN_DIGITS)
    return text


class NumberFormatter:
    def __init__(self, locale_code: str, currency_code: str):
        self.locale = locale_code.replace("-", "_")
        self.currency = currency_code

    def _symbols(self):
        loc = Locale.parse(self.locale)
        ns = getattr(loc, "default_numbering_system", "latn") or "latn"
        try:
            return loc.number_symbols[ns]
        except Exception:
            return loc.number_symbols["latn"]

    def format_large_number(self, number: float) -> str:
        return localize_digits(format_decimal(number, locale=self.locale), self.locale)

    def format_currency_amount(self, amount: float) -> str:
        return localize_digits(format_currency(amount, self.currency, locale=self.locale), self.locale)

    def format_percentage(self, value: float) -> str:
        # Babel expects 0.75 for 75%.
        return localize_digits(format_percent(value, locale=self.locale), self.locale)

    def get_decimal_separator(self) -> str:
        return localize_digits(str(self._symbols().get("decimal", ".")), self.locale)

    def get_thousands_separator(self) -> str:
        return localize_digits(str(self._symbols().get("group", ",")), self.locale)

    def get_currency_symbol(self) -> str:
        return get_currency_symbol(self.currency, locale=self.locale)

    def use_arabic_indic_numerals(self) -> bool:
        return self.locale.startswith("ar") or self.locale.startswith("fa")

    def numeral_system_name(self) -> str:
        if self.locale.startswith("ar"):
            return "Arabic-Indic"
        if self.locale.startswith("fa"):
            return "Persian digits"
        if self.locale.startswith("hi"):
            return "Devanagari script, Western digits by CLDR default"
        return "Western Arabic"
