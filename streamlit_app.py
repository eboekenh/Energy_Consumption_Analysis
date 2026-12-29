"""Interactive version of the energy consumption analysis.

Run with:
    streamlit run streamlit_app.py
"""

import pandas as pd
import streamlit as st

from analysis import EnergyAnalyzer
from language import choose_language, number, t

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

st.set_page_config(page_title="Energy Consumption Analysis", page_icon="⚡", layout="wide")
choose_language(st.sidebar)
st.title(t("Energy Consumption Analysis"))


@st.cache_data
def sample_data() -> pd.DataFrame:
    return EnergyAnalyzer(None).generate_sample_data(days=365)


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Add the time columns that the charts need."""
    df = df.dropna(subset=["timestamp", "consumption_kwh"]).copy()
    df["hour"] = df["timestamp"].dt.hour
    df["month"] = df["timestamp"].dt.month
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    return df


with st.sidebar:
    st.header(t("Data"))
    upload = st.file_uploader(t("CSV with timestamp and consumption_kwh"), type="csv")
    st.caption(t("Optional column: temperature_c. The file is used for this session only."))

if upload is not None:
    try:
        data = pd.read_csv(upload)
        data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
        data["consumption_kwh"] = pd.to_numeric(data["consumption_kwh"], errors="coerce")
    except (KeyError, ValueError, pd.errors.ParserError):
        st.error(t("The file needs the columns timestamp and consumption_kwh."))
        st.stop()
else:
    data = sample_data()
    st.info(t("Simulated sample data for one year, not real measurements. Upload your own CSV in the sidebar."))

data = prepare(data)
if data.empty:
    st.error(t("No usable rows found."))
    st.stop()

first, last = data["timestamp"].min().date(), data["timestamp"].max().date()
with st.sidebar:
    period = st.date_input(t("Period"), (first, last), min_value=first, max_value=last)
    days = st.multiselect(t("Weekdays"), WEEKDAYS, default=WEEKDAYS, format_func={day: t(day) for day in WEEKDAYS}.get)

if len(period) == 2:
    data = data[data["timestamp"].dt.date.between(*period)]
data = data[data["day_of_week"].isin([WEEKDAYS.index(d) for d in days])]
if data.empty:
    st.warning(t("No data for this selection."))
    st.stop()

daily = data.groupby(data["timestamp"].dt.date)["consumption_kwh"].sum()
hourly = data.groupby("hour")["consumption_kwh"].mean()
a, b, c = st.columns(3)
a.metric(t("Average per day"), f"{number(daily.mean())} kWh")
b.metric(t("Highest hour"), f"{number(data['consumption_kwh'].max())} kWh")
c.metric(t("Busiest time of day"), f"{hourly.idxmax()}:00")

st.subheader(t("Average consumption by hour"))
st.line_chart(hourly, x_label=t("Hour"), y_label="kWh")

left, right = st.columns(2)
with left:
    st.subheader(t("Total by month"))
    st.bar_chart(data.groupby("month")["consumption_kwh"].sum(), x_label=t("Month"), y_label="kWh")
with right:
    st.subheader(t("Weekday and weekend"))
    kind = data["day_of_week"].ge(5).map({False: t("Weekday"), True: t("Weekend")})
    st.bar_chart(data.groupby(kind)["consumption_kwh"].mean(), x_label="", y_label=t("kWh per hour"))

if "temperature_c" in data.columns:
    r = data["consumption_kwh"].corr(data["temperature_c"])
    st.subheader(t("Temperature and consumption (correlation {r})", r=number(r, 2)))
    st.scatter_chart(
        data.sample(min(2000, len(data)), random_state=1),
        x="temperature_c", y="consumption_kwh", x_label="°C", y_label="kWh", size=12,
    )
