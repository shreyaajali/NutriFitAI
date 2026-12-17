import streamlit as st
from assistant.recipes import suggest_recipes
from ui import setup
setup()

st.title("Recipe Ideas")

left, right = st.columns(2)
diet = left.selectbox("Diet", ["Vegetarian", "Eggetarian", "Non-vegetarian"])
meal = right.selectbox("Meal", ["Breakfast", "Lunch", "Dinner", "Snack", "Post-workout"])
have = st.text_input("Ingredients you have at home (optional)", placeholder="oats, milk, banana, peanuts")
avoid = st.text_input("Allergies or foods to avoid (optional)", placeholder="peanuts, dairy")

if st.button("Suggest recipes"):
    try:
        with st.spinner("Creating recipes..."):
            st.session_state.recipes = suggest_recipes(diet, meal, have, avoid)
    except Exception as error:
        st.error(f"Could not create recipes: {error}")

for recipe in st.session_state.get("recipes", []):
    with st.expander(f"{recipe['name']} ({recipe.get('time_minutes', '?')} min)", expanded=True):
        st.write(recipe.get("why", ""))
        st.metric("Calories (estimate)", recipe.get("calories_kcal", "n/a"))
        st.metric("Protein (estimate, g)", recipe.get("protein_g", "n/a"))
        st.write("**Ingredients**")
        for item in recipe.get("ingredients", []):
            st.write(f"- {item}")
        st.write("**Steps**")
        for number, step in enumerate(recipe["steps"], 1):
            st.write(f"{number}. {step}")

if "recipes" in st.session_state:
    st.caption("AI-generated ideas with rough nutrition estimates. Check ingredients against your allergies.")