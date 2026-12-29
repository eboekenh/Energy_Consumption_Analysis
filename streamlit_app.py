"""Interactive version of the energy consumption analysis.

Run with:
    streamlit run streamlit_app.py
"""

import pandas as pd
import streamlit as st

from analysis import EnergyAnalyzer

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

st.set_page_config(page_title="Energy Consumption Analysis", page_icon="⚡", layout="wide")
st.title("Energy Consumption Analysis")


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
    st.header("Data")
    upload = st.file_uploader("CSV with timestamp and consumption_kwh", type="csv")
    st.caption("Optional column: temperature_c. The file is used for this session only.")

if upload is not None:
    try:
        data = pd.read_csv(upload)
        data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
        data["consumption_kwh"] = pd.to_numeric(data["consumption_kwh"], errors="coerce")
    except (KeyError, ValueError, pd.errors.ParserError):
        st.error("The file needs the columns timestamp and consumption_kwh.")
        st.stop()
else:
    data = sample_data()
    st.info("Simulated sample data for one year, not real measurements. Upload your own CSV in the sidebar.")

data = prepare(data)
if data.empty:
    st.error("No usable rows found.")
    st.stop()

first, last = data["timestamp"].min().date(), data["timestamp"].max().date()
with st.sidebar:
    period = st.date_input("Period", (first, last), min_value=first, max_value=last)
    days = st.multiselect("Weekdays", WEEKDAYS, default=WEEKDAYS)

if len(period) == 2:
    data = data[data["timestamp"].dt.date.between(*period)]
data = data[data["day_of_week"].isin([WEEKDAYS.index(d) for d in days])]
if data.empty:
    st.warning("No data for this selection.")
    st.stop()

daily = data.groupby(data["timestamp"].dt.date)["consumption_kwh"].sum()
hourly = data.groupby("hour")["consumption_kwh"].mean()
a, b, c = st.columns(3)
a.metric("Average per day", f"{daily.mean():,.0f} kWh")
b.metric("Highest hour", f"{data['consumption_kwh'].max():,.0f} kWh")
c.metric("Busiest time of day", f"{hourly.idxmax()}:00")

st.subheader("Average consumption by hour")
st.line_chart(hourly, x_label="Hour", y_label="kWh")

left, right = st.columns(2)
with left:
    st.subheader("Total by month")
    st.bar_chart(data.groupby("month")["consumption_kwh"].sum(), x_label="Month", y_label="kWh")
with right:
    st.subheader("Weekday and weekend")
    kind = data["day_of_week"].ge(5).map({False: "Weekday", True: "Weekend"})
    st.bar_chart(data.groupby(kind)["consumption_kwh"].mean(), x_label="", y_label="kWh per hour")

if "temperature_c" in data.columns:
    r = data["consumption_kwh"].corr(data["temperature_c"])
    st.subheader(f"Temperature and consumption (correlation {r:.2f})")
    st.scatter_chart(
        data.sample(min(2000, len(data)), random_state=1),
        x="temperature_c", y="consumption_kwh", x_label="°C", y_label="kWh", size=12,
    )
