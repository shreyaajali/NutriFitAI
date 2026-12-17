import json
import random
import sys
from datetime import datetime, timedelta
from database.db import run

if "--remove" in sys.argv:
    run("DELETE FROM meals WHERE foods LIKE '%Sample meal%'")
    sys.exit("Sample meals removed.")

random.seed(1)
for d in range(1, 15):
    day = datetime.now() - timedelta(days=d)
    for hour, kcal in [(9, 450), (13, 700), (20, 650)]:
        k = kcal * random.uniform(0.8, 1.2)
        totals = {"Calories (kcal)": round(k), "Protein (g)": round(k * 0.055),
                  "Carbohydrates (g)": round(k * 0.125), "Fat (g)": round(k * 0.031)}
        when = day.replace(hour=hour, minute=0, second=0, microsecond=0).isoformat(timespec="seconds")
        run("INSERT INTO meals (eaten_at, foods, totals) VALUES (?, ?, ?)",
            (when, json.dumps(["Sample meal"]), json.dumps(totals)))
print("Added 14 days of sample meals.")