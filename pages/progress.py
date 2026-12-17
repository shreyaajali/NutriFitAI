from datetime import date, timedelta
import pandas as pd
import streamlit as st
from database.db import get_meals, get_profile
from nutrition.targets import calculate_targets

st.title("Progress")
profile = get_profile()
if not profile:
    st.info("Open Profile in the sidebar and save your details first.")
    st.stop()

targets = calculate_targets(profile)
nutrient = st.selectbox("Nutrient", list(targets))
period = st.radio("Period", ["Week", "Month", "Year"], horizontal=True)
days = {"Week": 7, "Month": 30, "Year": 365}[period]

def daily_total(day, label):
    return sum((m.get("totals") or {}).get(label) or 0 for m in get_meals(day))

today = date.today()
dates = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
df = pd.DataFrame({
    "Date": pd.to_datetime(dates),
    "Eaten": [daily_total(d, nutrient) for d in dates],
}).set_index("Date")

logged = df[df["Eaten"] > 0]
if logged.empty:
    st.write("No meals saved in this period yet.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Daily target", targets[nutrient])
c2.metric("Average (logged days)", f"{logged['Eaten'].mean():.0f}")
c3.metric("Days logged", len(logged))

if period == "Year":
    st.caption("Monthly average of days with saved meals")
    st.bar_chart(logged.resample("MS").mean())
else:
    st.bar_chart(df)