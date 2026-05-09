"""Calendar conversions used by the country explorer."""
from __future__ import annotations

from datetime import date


class CalendarConverter:
    def __init__(self, locale_code: str):
        self.locale = locale_code.replace("-", "_")

    def get_gregorian(self, dt: date) -> str:
        return dt.strftime("%Y-%m-%d")

    def gregorian_to_hijri(self, dt: date) -> str:
        try:
            from hijri_converter import convert
            h = convert.Gregorian(dt.year, dt.month, dt.day).to_hijri()
            return f"{h.year}/{h.month:02d}/{h.day:02d} AH"
        except Exception as exc:
            return f"Install hijri-converter to enable Hijri conversion ({exc})"

    def gregorian_to_jalali(self, dt: date) -> str:
        try:
            import jdatetime
            jd = jdatetime.date.fromgregorian(date=dt)
            return jd.strftime("%Y/%m/%d")
        except Exception as exc:
            return f"Install jdatetime to enable Solar Hijri conversion ({exc})"

    def gregorian_to_japanese(self, dt: date) -> str:
        if dt >= date(2019, 5, 1):
            era = "令和 (Reiwa)"
            year = dt.year - 2018
        elif dt >= date(1989, 1, 8):
            era = "平成 (Heisei)"
            year = dt.year - 1988
        elif dt >= date(1926, 12, 25):
            era = "昭和 (Shōwa)"
            year = dt.year - 1925
        else:
            era = "Pre-Shōwa"
            year = dt.year
        era_year = "元" if year == 1 and era.startswith("令和") else str(year)
        return f"{era} {era_year}年 {dt.month}月 {dt.day}日"

    def gregorian_to_indian_civil(self, dt: date) -> str:
        # Compact approximation of the Indian national calendar (Saka). Good for demonstration.
        # Chaitra 1 is March 22 in normal Gregorian years, March 21 in Gregorian leap years.
        def is_leap(y: int) -> bool:
            return y % 400 == 0 or (y % 4 == 0 and y % 100 != 0)

        month_names = [
            "Chaitra", "Vaisakha", "Jyaishtha", "Ashadha", "Shravana", "Bhadra",
            "Ashwin", "Kartika", "Agrahayana", "Pausha", "Magha", "Phalguna"
        ]
        start_day = 21 if is_leap(dt.year) else 22
        saka_year = dt.year - 78
        start = date(dt.year, 3, start_day)
        if dt < start:
            saka_year -= 1
            prev_start_day = 21 if is_leap(dt.year - 1) else 22
            start = date(dt.year - 1, 3, prev_start_day)
        day_of_year = (dt - start).days
        month_lengths = [31 if is_leap(start.year) else 30, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 30]
        month_index = 0
        while month_index < 12 and day_of_year >= month_lengths[month_index]:
            day_of_year -= month_lengths[month_index]
            month_index += 1
        return f"{day_of_year + 1} {month_names[month_index]} {saka_year} Saka"

    def get_relevant_calendar(self, dt: date) -> dict[str, str]:
        result = {"Gregorian": self.get_gregorian(dt)}
        if self.locale in {"ar_EG", "ar_SA"}:
            result["Hijri"] = self.gregorian_to_hijri(dt)
        if self.locale == "fa_IR":
            result["Solar Hijri (Jalali)"] = self.gregorian_to_jalali(dt)
        if self.locale == "ja_JP":
            result["Japanese Imperial"] = self.gregorian_to_japanese(dt)
        if self.locale == "hi_IN":
            result["Indian National Calendar"] = self.gregorian_to_indian_civil(dt)
        if self.locale == "zh_CN":
            result["Chinese Lunar"] = "Lunar calendar varies by astronomical calculation; displayed here as a localization note."
        return result
