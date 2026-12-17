def calculate_targets(p):
    male = p["gender"] == "Male"
    bmr = 10 * p["weight"] + 6.25 * p["height"] - 5 * p["age"] + (5 if male else -161)
    factor = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "Very active": 1.725}[p["activity"]]
    change = {"Lose weight": -400, "Maintain": 0, "Gain muscle": 300}[p["goal"]]
    calories = max(round(bmr * factor + change), 1500 if male else 1200)
    per_kg = {"Lose weight": 1.6, "Maintain": 1.2, "Gain muscle": 1.8}[p["goal"]]
    protein = round(p["weight"] * per_kg)
    fat = round(calories * 0.27 / 9)
    carbs = max(round((calories - protein * 4 - fat * 9) / 4), 0)
    return {"Calories (kcal)": calories, "Protein (g)": protein,
            "Carbohydrates (g)": carbs, "Fat (g)": fat}