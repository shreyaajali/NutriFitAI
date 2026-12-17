import io
import json
import os
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image, ImageOps
import os
api_key = os.environ.get("GEMINI_API_KEY")

try:
    os.environ.setdefault("GEMINI_API_KEY", st.secrets["GEMINI_API_KEY"])
except Exception:
    pass

MODEL = os.getenv("NUTRIFIT_MODEL", "gemini-3.8-flash")
NUTRIENTS = ["Calories (kcal)", "Protein (g)", "Carbohydrates (g)", "Fat (g)",
             "Saturated fat (g)", "Fibre (g)", "Sugar (g)", "Cholesterol (mg)", "Sodium (mg)",
             "Vitamin A (µg)", "Vitamin B12 (µg)", "Vitamin C (mg)", "Vitamin D (µg)",
             "Vitamin E (mg)", "Vitamin K (µg)", "Calcium (mg)", "Iron (mg)",
             "Magnesium (mg)", "Potassium (mg)", "Zinc (mg)"]

@st.cache_resource
def client():
    client = genai.Client(api_key=os.environ.get("SOMETHING"))  # created once and reused, so there is no new connection each time

def analyze_food(image_bytes):
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")
    image.thumbnail((640, 640))
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=75)

    hint = ""
    if os.getenv("NUTRIFIT_HINT") == "1":  # the slow local model is now optional
        try:
            from models.food_recognizer import recognize_food
            best = recognize_food(io.BytesIO(buffer.getvalue()))[0]
            if best["score"] >= 0.8:
                hint = best["label"]
        except Exception:
            pass

    prompt = ("List each food in this photo with its estimated weight and the nutrients for that "
              "weight. Return only a compact JSON list. Each item has the keys food, grams and: "
              + ", ".join(NUTRIENTS) + ". Use numbers, or null if unsure. No food means [].")
    if hint:
        prompt += f" A local classifier suggests '{hint}'. Ignore that if the photo disagrees."

    response = client().models.generate_content(
        model=MODEL,
        contents=[types.Part.from_bytes(data=buffer.getvalue(), mime_type="image/jpeg"), prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(thinking_level="low")),
    )
    return hint, json.loads(response.text)

 
def get_api_key():
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        try:
            if st.secrets.get(name):
                return st.secrets[name]
        except Exception:
            pass
        if os.environ.get(name):
            return os.environ[name]
    return None

_client = None

def client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=get_api_key())
    return _client