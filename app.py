from datetime import date, datetime, timedelta
from html import escape
import streamlit as st
from analytics.alerts import get_alerts
from database.db import get_meals, get_meals_since, delete_meal, get_profile, add_water, get_water
from nutrition.targets import calculate_targets
from ui import setup, ring, bar
st.set_page_config(page_title="NutriFit AI", page_icon="🥗")
setup()
profile = get_profile()
hour = datetime.now().hour
hello = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
goal_chip = escape(profile["goal"]) if profile else "Welcome"
st.markdown(f'<div class="hero"><span class="chip">{goal_chip}</span><h1>{hello}</h1>'
            f'<p>Your food, fuel and progress for today.</p></div>', unsafe_allow_html=True)
if not profile:
    st.info("Open Profile in the sidebar and save your details first.")
    st.stop()

target = calculate_targets(profile)
meals = get_meals(date.today())
water = get_water(date.today())
week = get_meals_since(date.today() - timedelta(days=6))
for kind, message in get_alerts(profile, target, meals, week, water):
    (st.warning if kind == "warning" else st.info)(message)

eaten = lambda label: sum(m["totals"].get(label) or 0 for m in meals)
water_goal = round(profile["weight"] * 35, -2)
left, right = st.columns([1, 1.2], gap="large")
left.markdown(ring(eaten("Calories (kcal)"), target["Calories (kcal)"]), unsafe_allow_html=True)
right.markdown(
    bar("Protein", eaten("Protein (g)"), target["Protein (g)"], "#3d8bff")
    + bar("Carbs", eaten("Carbohydrates (g)"), target["Carbohydrates (g)"], "#8ec5ff")
    + bar("Fat", eaten("Fat (g)"), target["Fat (g)"], "#38bdf8")
    + bar("Water", water, water_goal, "#38bdf8", "ml"), unsafe_allow_html=True)
if right.button("+ Glass of water (250 ml)"):
    add_water(250)
    st.rerun()

st.markdown("### Today's meals")
if not meals:
    st.caption("No meals saved yet. Open Log Food to add one.")
for meal in meals:
    kcal = meal["totals"].get("Calories (kcal)") or 0
    st.markdown(f'<div class="meal"><b>{meal["time"]}</b><span>{escape(", ".join(meal["foods"]))}</span>'
                f'<em>{kcal:.0f} kcal</em></div>', unsafe_allow_html=True)
    if st.button("Remove", key=meal["id"]):
        delete_meal(meal["id"])
        st.rerun()

        