from ui import setup
setup()

import base64
import io
import streamlit as st
from PIL import Image, ImageOps
from database.db import save_meal, get_profile
from models.gemini_vision import analyze_food, NUTRIENTS
from nutrition.targets import calculate_targets
from ui import photo_html, stat, split_bar, food_card


st.markdown('<div class="hero"><span class="chip">AI Food Scanner</span><h1>Scan your meal</h1>'
            '<p>Upload or capture a photo. NutriFit AI finds every food and estimates its nutrition.</p></div>',
            unsafe_allow_html=True)

choice = st.radio("Add a food photo", ["Upload", "Camera"], horizontal=True)
if choice == "Camera":
    picture = st.camera_input("Take a photo of your food")
else:
    picture = st.file_uploader("Upload a photo", type=["jpg", "jpeg", "png", "avif"])
if not picture:
    st.stop()

preview = ImageOps.exif_transpose(Image.open(picture)).convert("RGB")
preview.thumbnail((640, 640))
buffer = io.BytesIO()
preview.save(buffer, "JPEG", quality=80)
b64 = base64.b64encode(buffer.getvalue()).decode()

slot = st.empty()
key = f"result_{picture.file_id}"
if key not in st.session_state:
    slot.markdown(photo_html(b64, True), unsafe_allow_html=True)  # scanning animation
    try:
        st.session_state[key] = analyze_food(picture.getvalue())
    except Exception as error:
        slot.empty()
        st.error(f"Analysis failed: {error}")
        st.stop()
slot.markdown(photo_html(b64, False), unsafe_allow_html=True)

hint, found = st.session_state[key]
st.write(found)
if not found:
    st.warning("No food found. Try a clearer photo.")
    st.stop()

with st.expander("Edit foods or weights"):
    rows = st.data_editor([{"food": f["food"], "grams": f["grams"]} for f in found], key=picture.file_id)

total = {}
for label in NUTRIENTS:
    known = [f[label] * (r["grams"] or 0) / f["grams"]
             for f, r in zip(found, rows) if f.get(label) is not None and f["grams"]]
    total[label] = round(sum(known), 2) if known else None

kcal, protein, carbs, fat = (total[n] or 0 for n in NUTRIENTS[:4])
profile = get_profile()
goal = calculate_targets(profile)["Calories (kcal)"] if profile else 0
note = f"{kcal / goal:.0%} of your daily goal" if goal else ""
tiles = (stat("Calories", kcal, "kcal", "#ff3b4e", note, 0) + stat("Protein", protein, "g", "#3d8bff", "", 1)
         + stat("Carbs", carbs, "g", "#8ec5ff", "", 2) + stat("Fat", fat, "g", "#ff7a86", "", 3))
st.markdown(f'<div class="tiles">{tiles}</div>' + split_bar(protein, carbs, fat), unsafe_allow_html=True)

cards = ""
for i, (f, r) in enumerate(zip(found, rows)):
    scale = (r["grams"] or 0) / f["grams"] if f["grams"] else 0
    cards += food_card(i, r["food"], r["grams"] or 0, (f.get("Calories (kcal)") or 0) * scale,
                       (f.get("Protein (g)") or 0) * scale)
st.markdown("### Detected foods")
st.markdown(cards, unsafe_allow_html=True)

with st.expander("All nutrients"):
    st.table({k: "not available" if v is None else str(v) for k, v in total.items()})
st.caption("AI estimates, not exact values. Unknown values may make totals low.")

saved_key = f"saved_{picture.file_id}"
if st.session_state.get(saved_key):
    st.success("Meal saved.")
elif st.button("Save meal", type="primary"):
    save_meal([r["food"] for r in rows if r["grams"]], total)
    st.session_state[saved_key] = True
    st.rerun()