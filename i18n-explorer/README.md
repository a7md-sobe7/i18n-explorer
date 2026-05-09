# i18n & l10n Country Explorer

A Python + Streamlit project that demonstrates internationalization (i18n) and localization (l10n) with real locale-aware formatting.

The app lets a user select a country and immediately see changes in:

- UI language through `gettext`
- dates, times, months, and first weekday through `Babel`
- numbers, currencies, percentages, decimal separators, and thousands separators through `Babel`
- RTL/LTR direction and CSS mirroring
- country-specific calendars such as Hijri, Japanese Imperial, Solar Hijri, and Indian National Calendar
- cultural conventions, address formats, working week, units, voltage, plugs, and taboos

## Tech Stack

- Python 3.10+
- Streamlit
- Babel
- gettext
- pytz
- pycountry
- hijri-converter
- jdatetime

## Project Structure

```text
i18n-explorer/
├── locales/
│   ├── ar/LC_MESSAGES/messages.po + messages.mo
│   ├── en/LC_MESSAGES/messages.po + messages.mo
│   ├── fr/LC_MESSAGES/messages.po + messages.mo
│   ├── zh/LC_MESSAGES/messages.po + messages.mo
│   ├── de/LC_MESSAGES/messages.po + messages.mo
│   ├── ja/LC_MESSAGES/messages.po + messages.mo
│   ├── hi/LC_MESSAGES/messages.po + messages.mo
│   ├── pt/LC_MESSAGES/messages.po + messages.mo
│   ├── ru/LC_MESSAGES/messages.po + messages.mo
│   └── fa/LC_MESSAGES/messages.po + messages.mo
├── src/
│   ├── locale_engine.py
│   ├── date_formatter.py
│   ├── number_formatter.py
│   ├── text_direction.py
│   ├── calendar_systems.py
│   ├── cultural_data.py
│   └── translation_loader.py
├── data/countries.json
├── compile_translations.py
├── streamlit_app.py
├── requirements.txt
└── README.md
```

## Supported Countries

| Country | Locale | Direction | Calendar Demo |
|---|---:|---:|---|
| Egypt | `ar_EG` | RTL | Gregorian + Hijri |
| United States | `en_US` | LTR | Gregorian |
| United Kingdom | `en_GB` | LTR | Gregorian |
| France | `fr_FR` | LTR | Gregorian |
| Germany | `de_DE` | LTR | Gregorian |
| Japan | `ja_JP` | LTR | Japanese Imperial |
| China | `zh_CN` | LTR | Gregorian + Lunar note |
| Saudi Arabia | `ar_SA` | RTL | Hijri |
| India | `hi_IN` | LTR | Indian National Calendar |
| Brazil | `pt_BR` | LTR | Gregorian |
| Russia | `ru_RU` | LTR | Gregorian |
| Iran | `fa_IR` | RTL | Solar Hijri / Jalali |

## Setup

```bash
cd i18n-explorer
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
pip install -r requirements.txt
python compile_translations.py
streamlit run streamlit_app.py
```

macOS/Linux:

```bash
source venv/bin/activate
pip install -r requirements.txt
python compile_translations.py
streamlit run streamlit_app.py
```

## Why gettext?

`gettext` separates source code from translation strings. The code uses stable English message IDs, while translators maintain `.po` files. The app loads compiled `.mo` files at runtime based on the selected country.

Example `.po` entry:

```po
msgid "Submit"
msgstr "إرسال"
```

## Why Babel?

Babel uses CLDR locale data, so date, currency, separators, and percent formatting follow locale conventions instead of hardcoded string rules.

Examples:

- US English: `$1,234.56`
- German: `1.234,56 €`
- French: `1 234,56 €`
- Japanese Yen: `￥1,235`

## i18n vs l10n

**Internationalization (i18n)** is designing software so it can support many languages and regions.

**Localization (l10n)** is adapting the software for one specific language, country, culture, and formatting convention.

This project demonstrates both:

- i18n: `gettext`, locale engine, translation catalogs, direction handling
- l10n: Egypt/USA/Japan/Germany/etc. date, currency, units, calendar, cultural data

## Notes

- `.mo` files are already included, but you can regenerate them with `python compile_translations.py`.
- The compiler script is pure Python and does not require the external GNU `msgfmt` binary.
- Plotly is not used.
