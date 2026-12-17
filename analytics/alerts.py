from datetime import datetime

FOODS = {
    "Protein (g)": "eggs (if you eat them), paneer, soy chunks, dal, curd",
    "Iron (mg)": "lentils, spinach, rajma, roasted chana",
    "Calcium (mg)": "milk, curd, ragi, sesame seeds",
    "Vitamin C (mg)": "amla, guava, oranges, lemon",
    "Fibre (g)": "oats, fruits, vegetables, whole grains",
}

def total(meals, label):
    return sum(m["totals"].get(label) or 0 for m in meals)

def get_alerts(profile, target, meals, week, water_ml):
    hour = datetime.now().hour
    on = lambda name: profile.get("alerts", {}).get(name, True)
    kcal, protein = total(meals, "Calories (kcal)"), total(meals, "Protein (g)")
    goal, protein_goal = target["Calories (kcal)"], target["Protein (g)"]
    out = []

    if on("calories") and kcal > goal:
        out.append(("warning", f"You are {kcal - goal:.0f} kcal over today's calorie target."))
    if on("calories") and hour >= 19 and meals and kcal < 0.75 * goal:
        out.append(("warning", f"Only {kcal:.0f} of {goal} kcal logged today. Eat enough or log missing meals."))
    if on("protein") and hour >= 19 and meals and protein < 0.75 * protein_goal:
        out.append(("warning", f"Protein is low: {protein:.0f} of {protein_goal} g. Try {FOODS['Protein (g)']}."))
    if on("meals") and 10 <= hour <= 21 and not meals:
        out.append(("info", "Reminder: you haven't logged a meal today."))
    if on("water") and hour >= 12 and water_ml < 0.4 * profile["weight"] * 35:
        out.append(("info", "Reminder: drink some water."))

    if on("suggestions"):
        male = profile["gender"] == "Male"
        reference = {"Fibre (g)": 30, "Calcium (mg)": 1000, "Iron (mg)": 19 if male else 29,
                     "Vitamin C (mg)": 80 if male else 65}
        for label, goal_value in reference.items():
            days = {m["date"] for m in week if m["totals"].get(label) is not None}
            if len(days) >= 3:  # need at least 3 days of data
                average = sum(m["totals"].get(label) or 0 for m in week) / len(days)
                if average < 0.7 * goal_value:
                    out.append(("info", f"{label.split(' (')[0]} is low this week. "
                                        f"Affordable options: {FOODS[label]}."))
    return out