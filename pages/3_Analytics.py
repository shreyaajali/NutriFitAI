from ui import setup
setup()

from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from database.db import get_meals_since, get_profile
from nutrition.targets import calculate_targets

COLORS = ["#3d8bff", "#8ec5ff", "#ff3b4e"]

def style(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_family="Inter", margin=dict(l=10, r=10, t=30, b=10),
                      legend_title_text="")
    fig.update_xaxes(gridcolor="#e8eadf")
    fig.update_yaxes(gridcolor="#e8eadf")
    return fig

st.markdown('<div class="hero"><span class="chip">Insights</span><h1>Your nutrition trends</h1>'
            '<p>See how your eating compares with your targets.</p></div>', unsafe_allow_html=True)

profile = get_profile()
if not profile:
    st.info("Save your profile first.")
    st.stop()
target = calculate_targets(profile)
cols = list(target)

period = st.radio("Period", ["Daily", "Weekly", "Monthly", "Yearly"], horizontal=True, index=1)
days = {"Daily": 1, "Weekly": 7, "Monthly": 30, "Yearly": 365}[period]
meals = get_meals_since(date.today() - timedelta(days=days - 1))
if not meals:
    st.info("No meals saved in this period.")
    st.stop()

df = pd.DataFrame([{"date": m["date"], "time": m["time"], "foods": ", ".join(m["foods"]),
                    **{c: m["totals"].get(c) or 0 for c in cols}} for m in meals])
daily = df.groupby("date")[cols].sum()

c1, c2, c3 = st.columns(3)
c1.metric("Average daily calories", round(daily[cols[0]].mean()))
c2.metric("Days logged", len(daily))
c3.metric("Days over target", int((daily[cols[0]] > target[cols[0]]).sum()))

if period == "Daily":
    chart = df.groupby("time")[cols].sum().reset_index().rename(columns={"time": "label"})
elif period == "Yearly":
    chart = daily.reset_index()
    chart["label"] = chart["date"].str[:7]
    chart = chart.groupby("label")[cols].mean().reset_index()  # average day in each month
else:
    chart = daily.reset_index().rename(columns={"date": "label"})

st.subheader("Calories compared with your target")
if period == "Daily":
    fig = px.bar(chart, x="label", y=cols[0], color_discrete_sequence=COLORS)
else:
    fig = px.line(chart, x="label", y=cols[0], markers=True, color_discrete_sequence=COLORS)
    fig.add_hline(y=target[cols[0]], line_dash="dash", line_color="#FF8B45", annotation_text="Target")
st.plotly_chart(style(fig), theme=None, use_container_width=True)
if period == "Yearly":
    st.caption("Each point is the average day in that month.")

st.subheader("Protein, carbohydrates and fat")
long = chart.melt(id_vars="label", value_vars=cols[1:], var_name="Nutrient", value_name="grams")
fig = px.bar(long, x="label", y="grams", color="Nutrient", barmode="group", color_discrete_sequence=COLORS)
st.plotly_chart(style(fig), theme=None, use_container_width=True)

st.subheader("Average macro split")
average = daily[cols[1:]].mean()
fig = px.pie(names=average.index, values=average.values, hole=0.55)