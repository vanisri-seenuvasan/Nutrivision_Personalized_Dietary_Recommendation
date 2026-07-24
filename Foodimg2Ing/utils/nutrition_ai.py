import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


def calculate_macros(user_data):
    """
    Dynamically calculate daily macronutrients (Calories, Protein, Carbs, Fats)
    using Mifflin–St Jeor + TDEE with NULL-safe handling.
    """

    # -------- NULL-SAFE USER DATA --------
    gender = (user_data.get("gender") or "male").strip().lower()

    try:
        age = int(user_data.get("age") or 25)
    except Exception:
        age = 25

    try:
        weight = float(user_data.get("weight") or 70)  # kg
    except Exception:
        weight = 70.0

    try:
        height = float(user_data.get("height") or 170)  # cm
    except Exception:
        height = 170.0

    goal = (user_data.get("goal") or "").strip().lower()
    activity = (user_data.get("activity") or "").strip().lower()

    # -------- BMR (Mifflin–St Jeor) --------
    if gender == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    # -------- ACTIVITY MULTIPLIERS --------
    activity_levels = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
        "very active": 1.9,
    }

    tdee = bmr * activity_levels.get(activity, 1.55)

    # -------- GOAL ADJUSTMENT --------
    if "lose" in goal or "fat" in goal:
        calories = tdee - 300
    elif "gain" in goal or "muscle" in goal:
        calories = tdee + 300
    else:
        calories = tdee

    # -------- MACRO SPLIT (Balanced) --------
    protein = (0.25 * calories) / 4  # grams
    carbs = (0.50 * calories) / 4
    fats = (0.25 * calories) / 9

    return {
        "calories": round(calories),
        "protein": round(protein),
        "carbs": round(carbs),
        "fats": round(fats),
    }


def generate_nutrition_plan(user_data):
    """
    Generates a personalized nutrition plan:
    - Accurate macro calculation (local)
    - AI-generated recipes (Gemini)
    """

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"error": "❌ GEMINI_API_KEY missing"}

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    # -------- STEP 1: LOCAL MACROS --------
    macros = calculate_macros(user_data)

    # -------- STEP 2: AI PROMPT --------
    prompt = f"""
You are a professional AI nutritionist and chef.

Create a personalized DAILY MEAL PLAN with 3 recipes:
Breakfast, Lunch, and Dinner.

USER PROFILE:
Gender: {user_data.get('gender')}
Age: {user_data.get('age')}
Height: {user_data.get('height')} cm
Weight: {user_data.get('weight')} kg
Goal: {user_data.get('goal')}
Activity Level: {user_data.get('activity')}
Allergies: {user_data.get('allergies')}
Diet Type: {user_data.get('diet')}
Muscle Gain: {user_data.get('muscle_gain')}
Timeline: {user_data.get('timeline')}

MACRO TARGETS:
Calories: {macros['calories']} kcal
Protein: {macros['protein']} g
Carbs: {macros['carbs']} g
Fats: {macros['fats']} g

Respond ONLY in valid JSON. No explanation text.

JSON FORMAT:
{{
  "macros": {{
    "calories": {macros['calories']},
    "protein": {macros['protein']},
    "carbs": {macros['carbs']},
    "fats": {macros['fats']}
  }},
  "recipes": [
    {{
      "meal": "Breakfast",
      "title": "Recipe name",
      "ingredients": ["ingredient + quantity"],
      "steps": ["step 1", "step 2"]
    }},
    {{
      "meal": "Lunch",
      "title": "Recipe name",
      "ingredients": ["ingredient + quantity"],
      "steps": ["step 1", "step 2"]
    }},
    {{
      "meal": "Dinner",
      "title": "Recipe name",
      "ingredients": ["ingredient + quantity"],
      "steps": ["step 1", "step 2"]
    }}
  ]
}}
"""

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # -------- JSON EXTRACTION --------
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            data = json.loads(text[start:end + 1])

            # Ensure macros always exist
            data.setdefault("macros", macros)
            data.setdefault("recipes", [])

            return data

        return {
            "macros": macros,
            "recipes": [],
            "error": "❌ Invalid JSON response from Gemini"
        }

    except Exception as e:
        return {
            "macros": macros,
            "recipes": [],
            "error": f"❌ Gemini API error: {str(e)}"
        }
