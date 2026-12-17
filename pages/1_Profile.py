import streamlit as st
from database.db import save_profile, get_profile
from nutrition.targets import calculate_targets
from ui import setup
setup()

st.title("My Profile")
old = get_profile() or {}

def choose(label, options, key):
    return st.selectbox(label, options, index=options.index(old.get(key, options[0])))

profile = {
    "age": st.number_input("Age (18+)", 18, 100, old.get("age", 21)),
    "height": st.number_input("Height (cm)", 120, 230, old.get("height", 170)),
    "weight": st.number_input("Weight (kg)", 35, 250, old.get("weight", 65)),
    "gender": choose("Gender", ["Male", "Female"], "gender"),
    "activity": choose("Activity", ["Sedentary", "Light", "Moderate", "Very active"], "activity"),
    "goal": choose("Goal", ["Maintain", "Lose weight", "Gain muscle"], "goal"),
}

st.subheader("Notifications")
saved = old.get("alerts", {})
profile["alerts"] = {
    "calories": st.checkbox("Calorie alerts", saved.get("calories", True)),
    "protein": st.checkbox("Low protein alerts", saved.get("protein", True)),
    "meals": st.checkbox("Meal logging reminders", saved.get("meals", True)),
    "water": st.checkbox("Water reminders", saved.get("water", True)),
    "suggestions": st.checkbox("Diet suggestions", saved.get("suggestions", True)),
}

if st.button("Save profile"):
    save_profile(profile)
    st.success("Profile saved.")
    st.table(calculate_targets(profile))