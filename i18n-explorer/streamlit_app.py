from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
import json
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.locale_engine import LocaleEngine
from src.date_formatter import DateFormatter
from src.number_formatter import NumberFormatter
from src.text_direction import TextDirectionHandler
from src.calendar_systems import CalendarConverter
from src.cultural_data import CULTURAL_DATA, USA_BASELINE

COUNTRIES = json.loads((ROOT / "data" / "countries.json").read_text(encoding="utf-8"))
COUNTRY_BY_LOCALE = {c["locale"]: c for c in COUNTRIES}
COLOR_HEX = {
    "green": "#2ecc71", "white": "#ffffff", "black": "#111111", "red": "#e74c3c", "purple": "#8e44ad",
    "blue": "#3498db", "gold": "#d4af37", "yellow": "#f1c40f", "saffron": "#ff9933",
}
COMMON_UI_STRINGS = [
    "Home", "Settings", "Submit", "Cancel", "Loading...", "Error occurred", "Welcome", "Search",
    "Profile", "Logout", "Save changes", "Delete", "Confirm", "Date", "Price"
]

st.set_page_config(page_title="i18n & l10n Country Explorer", page_icon="🌍", layout="wide")

with st.sidebar:
    st.header("🌍 Country")
    selected_label = st.selectbox(
        "Select a country",
        options=[f"{c['flag']} {c['country_en']} — {c['locale']}" for c in COUNTRIES],
        index=0,
    )

selected_index = [f"{c['flag']} {c['country_en']} — {c['locale']}" for c in COUNTRIES].index(selected_label)
country = COUNTRIES[selected_index]
locale_code = country["locale"]
engine = LocaleEngine(locale_code)
_ = engine.translate
text_dir = TextDirectionHandler(locale_code)
st.markdown(text_dir.streamlit_css(), unsafe_allow_html=True)

st.title("🌍 " + _("i18n & l10n Country Explorer"))
st.caption("Python + Streamlit demo using Babel, gettext, pytz, and locale-aware cultural data.")

tabs = st.tabs([
    "🌍 " + _("Country Selector & Overview"),
    "📅 " + _("Date, Time & Calendar"),
    "🔢 " + _("Numbers, Currency & Units"),
    "🎨 " + _("Cultural Differences"),
    "🔤 " + _("Translation Demo"),
])


def table(rows):
    st.dataframe(rows, use_container_width=True, hide_index=True)


def current_us_formatter() -> DateFormatter:
    return DateFormatter("en_US", "America/New_York")


def format_unit_temperature(celsius: float, country_info: dict) -> str:
    if country_info["temperature_unit"] == "Fahrenheit":
        return f"{(celsius * 9/5) + 32:.1f} °F"
    return f"{celsius:.1f} °C"


def format_unit_distance(km: float, country_info: dict) -> str:
    if country_info["distance_unit"] == "miles":
        return f"{km * 0.621371:.2f} miles"
    return f"{km:.2f} km"


with tabs[0]:
    st.subheader(_("Country Selector & Overview"))
    dt_formatter = DateFormatter(locale_code, country["timezone"])
    now = dt_formatter.get_current_local_time()
    badge_class = "rtl-badge" if engine.get_text_direction() == "rtl" else "ltr-badge"

    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown(f"""
        <div class="locale-card">
            <h2>{country['flag']} {country['country_local']}</h2>
            <p><strong>{_('Country')}:</strong> {country['country_en']}</p>
            <p><strong>{_('Language')}:</strong> {country['language']} · <strong>{_('Script')}:</strong> {country['script']}</p>
            <p><strong>{_('Direction')}:</strong> <span class="{badge_class}">{country['direction']}</span></p>
            <p><strong>{_('Locale Code')}:</strong> <code>{locale_code}</code></p>
            <p><strong>{_('Calendar')}:</strong> {country['calendar']}</p>
            <p><strong>{_('Timezone')}:</strong> {country['timezone']}</p>
            <p><strong>{_('Current Local Time')}:</strong> {dt_formatter.format_medium_datetime(now)}</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.metric(_("Locale Code"), locale_code)
        st.metric(_("Text Direction"), engine.get_text_direction().upper())
        st.metric(_("Current Local Time"), now.strftime("%H:%M:%S"))
        st.info(f"Babel display name: {engine.get_locale_display_name()}")

    st.markdown("#### PK-style Locale Mapping")
    table([
        {_("Country"): c["country_en"], _("Locale Code"): c["locale"], _("Language"): c["language"], _("Direction"): c["direction"], _("Calendar"): c["calendar"]}
        for c in COUNTRIES
    ])

with tabs[1]:
    st.subheader(_("Date, Time & Calendar"))
    selected_date = st.date_input(_("Pick a date"), value=date.today())
    selected_dt = datetime.combine(selected_date, datetime.now().time())
    selected_formatter = DateFormatter(locale_code, country["timezone"])
    us_formatter = current_us_formatter()

    rows = [
        {"Format Type": _("Full Date"), _("Your Country"): selected_formatter.format_full_date(selected_date), "USA (en_US)": us_formatter.format_full_date(selected_date)},
        {"Format Type": _("Short Date"), _("Your Country"): selected_formatter.format_short_date(selected_date), "USA (en_US)": us_formatter.format_short_date(selected_date)},
        {"Format Type": _("Time"), _("Your Country"): selected_formatter.format_time_12h_24h(selected_dt), "USA (en_US)": us_formatter.format_time_12h_24h(selected_dt)},
        {"Format Type": _("First Day of Week"), _("Your Country"): selected_formatter.get_week_start_day(), "USA (en_US)": us_formatter.get_week_start_day()},
        {"Format Type": _("Month Names"), _("Your Country"): ", ".join(selected_formatter.get_month_names()), "USA (en_US)": ", ".join(us_formatter.get_month_names())},
        {"Format Type": _("Day Names"), _("Your Country"): ", ".join(selected_formatter.get_day_names()), "USA (en_US)": ", ".join(us_formatter.get_day_names())},
    ]
    table(rows)

    st.markdown("### " + _("Calendar Systems"))
    cal = CalendarConverter(locale_code)
    cal_rows = [{"Calendar": k, "Date": v} for k, v in cal.get_relevant_calendar(selected_date).items()]
    table(cal_rows)

with tabs[2]:
    st.subheader(_("Numbers, Currency & Units"))
    nf = NumberFormatter(locale_code, country["currency"])
    us_nf = NumberFormatter("en_US", "USD")
    number_value = st.number_input(_("Large Number"), value=1234567.89, step=1000.0)
    percent_value = st.slider(_("Percentage"), 0, 100, 75) / 100

    rows = [
        {"What": _("Large Number"), _("Selected Country"): nf.format_large_number(number_value), "USA (en_US)": us_nf.format_large_number(number_value)},
        {"What": _("Currency"), _("Selected Country"): nf.format_currency_amount(1000), "USA (en_US)": us_nf.format_currency_amount(1000)},
        {"What": _("Percentage"), _("Selected Country"): nf.format_percentage(percent_value), "USA (en_US)": us_nf.format_percentage(percent_value)},
        {"What": _("Decimal Separator"), _("Selected Country"): nf.get_decimal_separator(), "USA (en_US)": us_nf.get_decimal_separator()},
        {"What": _("Thousands Separator"), _("Selected Country"): nf.get_thousands_separator(), "USA (en_US)": us_nf.get_thousands_separator()},
        {"What": _("Currency Symbol"), _("Selected Country"): nf.get_currency_symbol(), "USA (en_US)": us_nf.get_currency_symbol()},
        {"What": _("Numeral System"), _("Selected Country"): nf.numeral_system_name(), "USA (en_US)": us_nf.numeral_system_name()},
    ]
    table(rows)

    st.markdown("### " + _("Unit Differences"))
    culture = CULTURAL_DATA[locale_code]
    rows = [
        {"Measurement": _("Temperature"), _("Selected Country"): format_unit_temperature(37, country), "USA": "98.6 °F"},
        {"Measurement": _("Distance"), _("Selected Country"): format_unit_distance(1, country), "USA": "0.62 miles"},
        {"Measurement": _("Weight"), _("Selected Country"): "1 kg" if country["weight_unit"] == "kg" else "2.2 lbs", "USA": "2.2 lbs"},
        {"Measurement": _("Paper Size"), _("Selected Country"): culture["paper_size"], "USA": USA_BASELINE["paper_size"]},
        {"Measurement": _("Voltage"), _("Selected Country"): culture["voltage"], "USA": USA_BASELINE["voltage"]},
        {"Measurement": _("Plug Type"), _("Selected Country"): culture["plug_type"], "USA": USA_BASELINE["plug_type"]},
        {"Measurement": _("Driving Side"), _("Selected Country"): culture["driving_side"], "USA": USA_BASELINE["driving_side"]},
    ]
    table(rows)

    col1, col2 = st.columns(2)
    with col1:
        celsius = st.number_input("Temperature converter: Celsius", value=37.0)
        st.success(format_unit_temperature(celsius, country))
    with col2:
        km = st.number_input("Distance converter: kilometers", value=1.0)
        st.success(format_unit_distance(km, country))

with tabs[3]:
    st.subheader(_("Cultural Differences"))
    culture = CULTURAL_DATA[locale_code]
    col1, col2, col3 = st.columns(3)
    col1.metric(_("Greeting"), culture["greeting"], culture["transliteration"]["greeting"])
    col2.metric(_("Formal Greeting"), culture["formal_greeting"], culture["transliteration"]["formal_greeting"])
    col3.metric(f"{_('Yes')} / {_('No')}", f"{culture['yes']} / {culture['no']}")

    st.markdown("### " + _("Color Meanings"))
    for color, meaning in culture["color_meanings"].items():
        hex_value = COLOR_HEX.get(color, "#cccccc")
        st.markdown(f"<span class='color-chip' style='background:{hex_value}'></span><strong>{color.title()}</strong> → {meaning}", unsafe_allow_html=True)

    st.markdown("### " + _("Address Format") + " & " + _("Phone Format"))
    col1, col2 = st.columns(2)
    with col1:
        st.code(culture["address_format"])
        st.write(f"**{_('Phone Format')}:** {culture['phone_format']}")
        st.write(f"**{_('Name Order')}:** {culture['name_order']}")
    with col2:
        st.code(USA_BASELINE["address_format"])
        st.write(f"**USA phone:** {USA_BASELINE['phone_format']}")
        st.write(f"**USA name order:** {USA_BASELINE['name_order']}")

    st.markdown("### " + _("Working Days"))
    table([
        {"Item": _("Working Days"), _("Selected Country"): culture["working_days"], "USA": USA_BASELINE["working_days"]},
        {"Item": _("Weekend"), _("Selected Country"): culture["weekend"], "USA": USA_BASELINE["weekend"]},
        {"Item": _("Notes"), _("Selected Country"): culture["religion_note"], "USA": USA_BASELINE["religion_note"]},
    ])

    st.markdown("### " + _("Symbols & Taboos"))
    st.write("**Taboos / etiquette:**")
    st.write("\n".join(f"- {item}" for item in culture["taboo_symbols"]))
    st.write(f"**Lucky numbers:** {', '.join(culture['lucky_numbers'])}")
    st.write(f"**Unlucky numbers:** {', '.join(culture['unlucky_numbers'])}")

with tabs[4]:
    st.subheader(_("Translation Demo"))
    rows = [{"English": s, _("Selected Language"): _(s)} for s in COMMON_UI_STRINGS]
    table(rows)

    st.markdown("### " + _("Try it yourself"))
    user_text = st.text_input(_("English text"), value="Welcome")
    translated = _(user_text)
    if translated == user_text and locale_code.split("_")[0] != "en":
        st.warning(_("No translation found for this exact sentence. Gettext returns the original text."))
    st.success(f"{_('Translated text')}: {translated}")

    st.markdown("### " + _("Show .po file structure"))
    lang = country["translation_lang"]
    po_path = ROOT / "locales" / lang / "LC_MESSAGES" / "messages.po"
    if po_path.exists():
        with st.expander(str(po_path.relative_to(ROOT)), expanded=False):
            st.code(po_path.read_text(encoding="utf-8"), language="po")
    else:
        st.info("No .po file found for this language; English fallback is used.")
