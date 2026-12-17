import json
import os
from datetime import date, timedelta
import streamlit as st
from google import genai
from google.genai import types
from database.db import get_meals, get_meals_since, get_profile
from nutrition.targets import calculate_targets

try:
    os.environ.setdefault("GEMINI_API_KEY", st.secrets["GEMINI_API_KEY"])
except Exception:
    pass

MODEL = os.getenv("NUTRIFIT_MODEL", "gemini-3.8-flash")
FAST = types.ThinkingConfig(thinking_level="low")

SYSTEM = (
    "You are NutriFit AI, a friendly nutrition and fitness coach for beginners in India. "
    "Reply in under 120 words with practical, affordable advice and simple homemade ideas. "
    "Use the user's data. If their diet is unknown, offer vegetarian options first. "
    "Say numbers are estimates. You are not a doctor: for medical conditions, pregnancy or "
    "eating disorders, advise seeing a professional. Never suggest crash diets. User data: "
)

@st.cache_resource
def client():
    return genai.Client()

def build_context():
    profile = get_profile()
    if not profile:
        return "No profile saved yet. Suggest filling in the Profile page."
    target = calculate_targets(profile)
    today = get_meals(date.today())
    week = get_meals_since(date.today() - timedelta(days=6))
    days = max(len({m["date"] for m in week}), 1)
    sums = lambda meals: {k: round(sum(m["totals"].get(k) or 0 for m in meals)) for k in target}
    return json.dumps({
        "profile": {k: profile[k] for k in ("age", "gender", "height", "weight", "activity", "goal")},
        "daily_targets": target,
        "eaten_today": sums(today),
        "average_per_logged_day_this_week": {k: round(v / days) for k, v in sums(week).items()},
        "recent_foods": [f for m in week for f in m["foods"]][-20:],
    })

def ask_stream(history):
    contents = [types.Content(role=m["role"], parts=[types.Part(text=m["text"])])
                for m in history[-6:]]
    config = types.GenerateContentConfig(system_instruction=SYSTEM + build_context(), thinking_config=FAST)
    for chunk in client().models.generate_content_stream(model=MODEL, contents=contents, config=config):
        if chunk.text:
            yield chunk.text