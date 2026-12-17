from datetime import date
import pytest
from database import db
from nutrition.targets import calculate_targets

PERSON = {"age": 25, "height": 175, "weight": 70, "gender": "Male",
          "activity": "Moderate", "goal": "Maintain"}

@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")  # never touches your real data

def test_calories_are_realistic():
    assert 2300 < calculate_targets(PERSON)["Calories (kcal)"] < 2900

def test_macros_add_up_to_calories():
    t = calculate_targets(PERSON)
    energy = t["Protein (g)"] * 4 + t["Carbohydrates (g)"] * 4 + t["Fat (g)"] * 9
    assert abs(energy - t["Calories (kcal)"]) < 30

def test_goals_change_the_target():
    lose = calculate_targets({**PERSON, "goal": "Lose weight"})["Calories (kcal)"]
    gain = calculate_targets({**PERSON, "goal": "Gain muscle"})["Calories (kcal)"]
    assert lose < calculate_targets(PERSON)["Calories (kcal)"] < gain

def test_safe_minimum_calories():
    small = {"age": 60, "height": 150, "weight": 40, "gender": "Female",
             "activity": "Sedentary", "goal": "Lose weight"}
    assert calculate_targets(small)["Calories (kcal)"] == 1200

def test_meal_save_read_delete():
    db.save_meal(["Dosa"], {"Calories (kcal)": 170})
    meals = db.get_meals(date.today())
    assert meals[0]["foods"] == ["Dosa"] and meals[0]["totals"]["Calories (kcal)"] == 170
    db.delete_meal(meals[0]["id"])
    assert db.get_meals(date.today()) == []

def test_profile_round_trip():
    assert db.get_profile() is None
    db.save_profile(PERSON)
    assert db.get_profile() == PERSON

def test_water_adds_up():
    db.add_water(250)
    db.add_water(250)
    assert db.get_water(date.today()) == 500