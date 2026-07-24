import pandas as pd
import re

# Load datasets (from SAME folder)
recipes = pd.read_csv("IndianFoodDatasetCSV.csv")
nutrients = pd.read_csv("ingredient_nutrition.csv")

nutrients["ingredient"] = nutrients["ingredient"].str.lower()

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    return text

def calculate_nutrition(ingredient_text):
    calories = protein = carbs = fat = fibre = 0
    text = clean_text(ingredient_text)

    for _, row in nutrients.iterrows():
        if row["ingredient"] in text:
            calories += row["calories"]
            protein += row["protein"]
            carbs += row["carbs"]
            fat += row["fat"]
            fibre += row["fibre"]

    return pd.Series([calories, protein, carbs, fat, fibre])

recipes[["Calories", "Protein", "Carbs", "Fat", "Fibre"]] = (
    recipes["TranslatedIngredients"].apply(calculate_nutrition)
)

recipes["Servings"] = recipes["Servings"].replace(0, 1)

recipes["Calories"] /= recipes["Servings"]
recipes["Protein"]  /= recipes["Servings"]
recipes["Carbs"]    /= recipes["Servings"]
recipes["Fat"]      /= recipes["Servings"]
recipes["Fibre"]    /= recipes["Servings"]

recipes.fillna(0, inplace=True)

recipes.to_csv("IndianFoodDataset_with_Nutrition.csv", index=False)

print("✅ DONE: Nutrition added successfully")
