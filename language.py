"""Interface language: English is the source text, German comes from the table below."""
import streamlit as st

GERMAN = {
    "Mon":
        "Mo",
    "Tue":
        "Di",
    "Wed":
        "Mi",
    "Thu":
        "Do",
    "Fri":
        "Fr",
    "Sat":
        "Sa",
    "Sun":
        "So",
    "Energy Consumption Analysis":
        "Analyse des Energieverbrauchs",
    "Data":
        "Daten",
    "CSV with timestamp and consumption_kwh":
        "CSV mit timestamp und consumption_kwh",
    "Optional column: temperature_c. The file is used for this session only.":
        "Optionale Spalte: temperature_c. Die Datei wird nur in dieser Sitzung verwendet.",
    "The file needs the columns timestamp and consumption_kwh.":
        "Die Datei braucht die Spalten timestamp und consumption_kwh.",
    "Simulated sample data for one year, not real measurements. Upload your own CSV in the sidebar.":
        "Simulierte Beispieldaten für ein Jahr, keine echten Messwerte. Links kannst du eine eigene CSV hochladen.",
    "No usable rows found.":
        "Keine verwendbaren Zeilen gefunden.",
    "Period":
        "Zeitraum",
    "Weekdays":
        "Wochentage",
    "No data for this selection.":
        "Keine Daten für diese Auswahl.",
    "Average per day":
        "Durchschnitt pro Tag",
    "Highest hour":
        "Höchster Stundenwert",
    "Busiest time of day":
        "Uhrzeit mit dem höchsten Verbrauch",
    "Average consumption by hour":
        "Durchschnittlicher Verbrauch nach Uhrzeit",
    "Hour":
        "Stunde",
    "Total by month":
        "Summe pro Monat",
    "Month":
        "Monat",
    "Weekday and weekend":
        "Werktag und Wochenende",
    "Weekday":
        "Werktag",
    "Weekend":
        "Wochenende",
    "kWh per hour":
        "kWh pro Stunde",
    "Temperature and consumption (correlation {r})":
        "Temperatur und Verbrauch (Korrelation {r})",
}


def choose_language(place=st) -> None:
    """Show the language switch. It starts in German for German browsers."""
    if "language_choice" not in st.session_state:
        locale = getattr(getattr(st, "context", None), "locale", None) or ""
        first = "Deutsch" if locale.lower().startswith("de") else "English"
        st.session_state.language_choice = st.session_state.get("language", first)
    # The widget key is dropped when a visitor changes the page, "language" stays.
    st.session_state.language = place.radio(
        "Language / Sprache", ["English", "Deutsch"], horizontal=True, key="language_choice"
    )


def is_german() -> bool:
    return st.session_state.get("language") == "Deutsch"


def t(text: str, **values) -> str:
    """Translate one interface text and fill in its values."""
    text = GERMAN.get(text, text) if is_german() else text
    return text.format(**values) if values else text


def number(value: float, digits: int = 0) -> str:
    """Format a number. German swaps the comma and the point."""
    text = f"{value:,.{digits}f}"
    return text.translate(str.maketrans(",.", ".,")) if is_german() else text
