"""Date, time, weekday, and month formatting with Babel."""
from __future__ import annotations

from datetime import date, datetime
import pytz
from babel import Locale
from babel.dates import format_date, format_time, format_datetime

ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def localize_digits(text: str, locale_code: str) -> str:
    lang = locale_code.split("_")[0]
    if lang == "ar":
        return text.translate(ARABIC_DIGITS)
    if lang == "fa":
        return text.translate(PERSIAN_DIGITS)
    return text


class DateFormatter:
    def __init__(self, locale_code: str, timezone_name: str):
        self.locale = locale_code.replace("-", "_")
        self.timezone_name = timezone_name
        self.timezone = pytz.timezone(timezone_name)

    def format_full_date(self, dt: date) -> str:
        return localize_digits(format_date(dt, format="full", locale=self.locale), self.locale)

    def format_short_date(self, dt: date) -> str:
        return localize_digits(format_date(dt, format="short", locale=self.locale), self.locale)

    def format_medium_datetime(self, dt: datetime) -> str:
        return localize_digits(format_datetime(dt, format="medium", locale=self.locale), self.locale)

    def format_time_12h_24h(self, dt: datetime) -> str:
        return localize_digits(format_time(dt, format="medium", locale=self.locale), self.locale)

    def get_current_local_time(self) -> datetime:
        return datetime.now(self.timezone)

    def get_week_start_day(self) -> str:
        locale = Locale.parse(self.locale)
        day_map = {
            0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday",
            4: "Friday", 5: "Saturday", 6: "Sunday",
        }
        english = day_map.get(locale.first_week_day, "Monday")
        localized_days = locale.days["format"]["wide"]
        localized = localized_days.get(locale.first_week_day, english)
        return f"{localized} ({english})"

    def get_month_names(self) -> list[str]:
        locale = Locale.parse(self.locale)
        months = locale.months["format"]["wide"]
        return [localize_digits(str(months[i]), self.locale) for i in range(1, 13)]

    def get_day_names(self) -> list[str]:
        locale = Locale.parse(self.locale)
        days = locale.days["format"]["wide"]
        order = [0, 1, 2, 3, 4, 5, 6]
        return [str(days[i]) for i in order]
