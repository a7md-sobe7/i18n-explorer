"""RTL/LTR utilities for Streamlit styling and Unicode wrapping."""
from __future__ import annotations


class TextDirectionHandler:
    RTL_LANGUAGES = {"ar", "fa", "he", "ur"}
    RTL_LOCALES = {"ar_EG", "ar_SA", "fa_IR", "he_IL", "ur_PK"}

    def __init__(self, locale_code: str):
        self.locale = locale_code.replace("-", "_")
        self.language = self.locale.split("_")[0]

    def get_direction(self) -> str:
        return "rtl" if self.locale in self.RTL_LOCALES or self.language in self.RTL_LANGUAGES else "ltr"

    def get_text_align(self) -> str:
        return "right" if self.get_direction() == "rtl" else "left"

    def get_css_direction_style(self) -> str:
        direction = self.get_direction()
        align = self.get_text_align()
        return f"direction: {direction}; text-align: {align};"

    def mirror_layout(self) -> bool:
        return self.get_direction() == "rtl"

    def wrap_rtl(self, text: str) -> str:
        if self.get_direction() == "rtl":
            return f"\u202B{text}\u202C"
        return text

    def streamlit_css(self) -> str:
        direction = self.get_direction()
        align = self.get_text_align()
        flex_dir = "row-reverse" if direction == "rtl" else "row"
        return f"""
        <style>
            .main, .block-container {{ direction: {direction}; text-align: {align}; }}
            [data-testid="stSidebar"] {{ direction: {direction}; text-align: {align}; }}
            .stTabs [data-baseweb="tab-list"] {{ flex-direction: {flex_dir}; }}
            .locale-card {{
                border: 1px solid rgba(49, 51, 63, 0.2);
                border-radius: 16px;
                padding: 1rem;
                margin: .25rem 0 1rem 0;
                background: rgba(250, 250, 250, .55);
            }}
            .rtl-badge, .ltr-badge {{
                display: inline-block;
                padding: .2rem .55rem;
                border-radius: 999px;
                font-weight: 700;
                color: white;
            }}
            .rtl-badge {{ background: #c0392b; }}
            .ltr-badge {{ background: #1f77b4; }}
            .color-chip {{
                display: inline-block;
                width: 18px;
                height: 18px;
                border-radius: 4px;
                margin-inline-end: 8px;
                vertical-align: middle;
                border: 1px solid rgba(0,0,0,.25);
            }}
        </style>
        """
