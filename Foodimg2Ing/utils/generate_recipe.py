import google.generativeai as genai
import os
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv()

def generate_recipe(prompt, user_data=None):
    """
    Generate recipe using Gemini API with optional user personalization
    """
    try:
        # Configure Gemini
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return {
                "title": "API Key Missing",
                "ingredients": ["Please set GEMINI_API_KEY in your environment variables"],
                "directions": ["Contact administrator"]
            }
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Enhanced prompt with strict formatting requirements
        formatted_prompt = f"""
You are a certified Indian nutritionist and chef.

{prompt}

CRITICAL RULES:
1. You MUST calculate Calories, Protein, Carbs, and Fats from ingredients.
2. Values must be realistic and practical.
3. Do NOT add explanations or extra text.
4. Follow the format EXACTLY.

FORMAT (STRICT):

Meal: <meal_name>
Title: <recipe title>

Macros:
Calories: <number> kcal
Protein: <number> g
Carbs: <number> g
Fats: <number> g

Ingredients:
- ingredient with quantity
- ingredient with quantity

Directions:
1. Step one
2. Step two
3. Step three
"""

        
        # Generate response
        response = model.generate_content(formatted_prompt)
        
        if not response.text:
            return {
                "title": "No response from AI",
                "ingredients": [],
                "directions": []
            }
        
        # Parse the response
        return parse_recipe_response(response.text)
        
    except Exception as e:
        print(f"Error in generate_recipe: {str(e)}")
        return {
            "title": f"Error: {str(e)}",
            "ingredients": [],
            "directions": []
        }
def parse_recipe_response(response_text):
    """
    Parse Gemini response into structured recipe data.
    Handles:
    - Meal line (ignored)
    - Title
    - Macros
    - Ingredients
    - Directions
    """
    recipe = {
        "title": "",
        "ingredients": "",
        "directions": "",
        "macros": {
            "calories": 0,
            "protein": 0,
            "carbs": 0,
            "fats": 0
        }
    }

    try:
        lines = [line.strip() for line in response_text.split("\n") if line.strip()]

        # ------------------ TITLE ------------------
        for line in lines:
            if line.lower().startswith("title:"):
                recipe["title"] = line.replace("Title:", "").strip()
                break

        if not recipe["title"]:
            recipe["title"] = "Untitled Recipe"

        # ------------------ MACROS ------------------
        recipe["macros"] = extract_macros(response_text)

        # ------------------ FIND SECTIONS ------------------
        ingredients_start = None
        directions_start = None

        for i, line in enumerate(lines):
            if line.lower().startswith("ingredients"):
                ingredients_start = i
            elif line.lower().startswith("directions"):
                directions_start = i
                break

        # ------------------ INGREDIENTS ------------------
        if ingredients_start is not None:
            end = directions_start if directions_start else len(lines)
            ingredient_lines = lines[ingredients_start + 1:end]

            cleaned_ingredients = []
            for line in ingredient_lines:
                line = re.sub(r"^[\-\•\*]+", "", line).strip()
                if line:
                    cleaned_ingredients.append(line)

            recipe["ingredients"] = format_as_html_list(cleaned_ingredients)

        # ------------------ DIRECTIONS ------------------
        if directions_start is not None:
            direction_lines = lines[directions_start + 1:]

            cleaned_directions = []
            for line in direction_lines:
                line = re.sub(r"^\d+\.\s*", "", line).strip()
                if line:
                    cleaned_directions.append(line)

            recipe["directions"] = format_as_html_list(
                cleaned_directions, numbered=True
            )

        return recipe

    except Exception as e:
        print("❌ Error parsing recipe:", str(e))
        recipe["title"] = "Parsing Error"
        recipe["ingredients"] = ""
        recipe["directions"] = "Failed to parse recipe."
        recipe["macros"] = {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
        return recipe

def format_as_html_list(items, numbered=False):
    """
    Convert a list of items to HTML format with <li> tags
    """
    if not items:
        return ""
    
    if numbered:
        # For directions: create numbered list
        html_list = ""
        for i, item in enumerate(items, 1):
            html_list += f"{i}. {item}<br>"
        return html_list
    else:
        # For ingredients: create bullet points
        html_list = ""
        for item in items:
            html_list += f"• {item}<br>"
        return html_list

def parse_ingredients_fallback(lines, ingredients_start, directions_start):
    """Fallback method to parse ingredients if array format fails"""
    ingredients = []
    if ingredients_start is not None and directions_start is not None:
        for i in range(ingredients_start + 1, directions_start):
            line = lines[i].strip()
            if line and not line.lower().startswith('directions'):
                # Remove bullet points, numbers, or dashes
                clean_line = re.sub(r'^[\-\*•\d\.\s]+', '', line)
                if clean_line:
                    ingredients.append(clean_line)
    return ingredients

def parse_directions_fallback(lines, directions_start):
    """Fallback method to parse directions if array format fails"""
    directions = []
    if directions_start is not None:
        for i in range(directions_start + 1, len(lines)):
            line = lines[i].strip()
            if line and not re.match(r'^\s*$', line):
                # Remove numbering if present
                clean_line = re.sub(r'^\d+\.\s*', '', line)
                if clean_line:
                    directions.append(clean_line)
    return directions


def extract_macros(text):
    macros = {}
    patterns = {
        "calories": r"Calories:\s*(\d+)",
        "protein": r"Protein:\s*(\d+)",
        "carbs": r"Carbs:\s*(\d+)",
        "fats": r"Fats:\s*(\d+)"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        macros[key] = int(match.group(1)) if match else 0

    return macros
