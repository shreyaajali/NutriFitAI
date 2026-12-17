import json
from google.genai import types
from assistant.chatbot import MODEL, FAST, build_context, client

def suggest_recipes(diet, meal, have, avoid):
    prompt = (
        f"Suggest 3 simple homemade Indian-style {meal.lower()} recipes for a {diet.lower()} eater. "
        f"Ingredients available at home: {have or 'not specified, keep them cheap and common'}. "
        f"Foods to avoid (allergies or dislikes): {avoid or 'none'}. Never include them. "
        "Help fill the user's remaining daily targets, using the data below. "
        'Return only a compact JSON list. Each item has the keys: "name", "time_minutes" (number), '
        '"why" (one short sentence), "ingredients" (list of strings with quantities), "steps" (at most '
        '5 short strings), "calories_kcal" (number) and "protein_g" (number). Nutrition numbers are '
        "rough estimates per serving.\nUser data: " + build_context()
    )
    response = client().models.generate_content(
        model=MODEL, contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", thinking_config=FAST))
    recipes = json.loads(response.text)
    return [r for r in recipes if isinstance(r, dict) and r.get("name") and r.get("steps")]