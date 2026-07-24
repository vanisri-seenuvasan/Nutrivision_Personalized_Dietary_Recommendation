from Foodimg2Ing import app
import pymysql
from flask import render_template,flash, request, redirect, url_for, session
from Foodimg2Ing.db import get_db_connection
from flask import Flask, render_template, request, redirect, url_for
import os  # <-- ✅ Add this line
from PIL import Image
import base64
from Foodimg2Ing.utils.photo_recipe import generate_recipe_from_image


# ---------------------------
# 1️⃣ AUTHENTICATION ROUTES
# ---------------------------

def safe_sql_text(value, fallback="Not specified", max_len=None):
    if isinstance(value, (list, tuple)):
        value = "\n".join(str(v) for v in value)
    if value is None or value == "":
        value = fallback
    value = str(value)
    if max_len:
        value = value[:max_len]
    return value


@app.route("/")
def landing():
    return render_template("landing.html")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not email or not password:
            flash("All fields are required")
            return redirect(url_for('signup'))

        connection = get_db_connection()
        cursor = connection.cursor()
        query = "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)"
        cursor.execute(query, (username, email, password))
        connection.commit()
        cursor.close()
        connection.close()

        # ✅ Save email in session for onboarding
        session['user_email'] = email

        return redirect(url_for('onboarding_gender'))  # Start onboarding
    return render_template('signup.html')



@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if user:
            # ✅ Store user_email in session
            session['user_email'] = email
            return redirect(url_for('home'))  # Redirect to home page after successful login
        else:
            flash("Invalid credentials")
            return redirect(url_for('login'))

    return render_template('login.html')


# ---------------------------
# 2️⃣ ONBOARDING FLOW ROUTES
# ---------------------------

@app.route('/onboarding/gender', methods=['GET', 'POST'])
def onboarding_gender():
    if request.method == 'POST':
        session['gender'] = request.form['gender']
        return redirect(url_for('onboarding_age'))
    return render_template('onboarding/gender.html')

@app.route('/onboarding/age', methods=['GET', 'POST'])
def onboarding_age():
    if request.method == 'POST':
        session['age'] = request.form['age']
        return redirect(url_for('onboarding_weight'))
    return render_template('onboarding/age.html')

@app.route('/onboarding/weight', methods=['GET', 'POST'])
def onboarding_weight():
    if request.method == 'POST':
        session['weight'] = request.form['weight']
        return redirect(url_for('onboarding_height'))
    return render_template('onboarding/weight.html')

@app.route('/onboarding/height', methods=['GET', 'POST'])
def onboarding_height():
    if request.method == 'POST':
        session['height'] = request.form['height']
        return redirect(url_for('onboarding_skill'))
    return render_template('onboarding/height.html')

@app.route('/onboarding/skill', methods=['GET', 'POST'])
def onboarding_skill():
    if request.method == 'POST':
        session['skill'] = request.form['skill']
        return redirect(url_for('onboarding_allergies'))
    return render_template('onboarding/skill.html')

@app.route('/onboarding/allergies', methods=['GET', 'POST'])
def onboarding_allergies():
    if request.method == 'POST':
        session['allergies'] = request.form['allergies']
        return redirect(url_for('onboarding_goal'))
    return render_template('onboarding/allergies.html')

@app.route('/onboarding/goal', methods=['GET', 'POST'])
def onboarding_goal():
    if request.method == 'POST':
        session['goal'] = request.form['goal']
        return redirect(url_for('onboarding_muscle_gain'))
    return render_template('onboarding/goal.html')

@app.route('/onboarding/muscle_gain', methods=['GET', 'POST'])
def onboarding_muscle_gain():
    if request.method == 'POST':
        session['muscle_gain'] = request.form['muscle_gain']
        return redirect(url_for('onboarding_activity'))
    return render_template('onboarding/muscle_gain.html')

@app.route('/onboarding/activity', methods=['GET', 'POST'])
def onboarding_activity():
    if request.method == 'POST':
        session['activity'] = request.form['activity']
        return redirect(url_for('onboarding_timeline'))
    return render_template('onboarding/activity.html')

@app.route('/onboarding/timeline', methods=['GET', 'POST'])
def onboarding_timeline():
    if request.method == 'POST':
        session['timeline'] = request.form['timeline']
        return redirect(url_for('onboarding_diet'))
    return render_template('onboarding/timeline.html')

@app.route('/onboarding/diet', methods=['GET', 'POST'])
def onboarding_diet():
    if request.method == 'POST':
        if 'user_email' not in session:
            flash('Session expired. Please log in again.')
            return redirect(url_for('login'))
        
        # Get all session data
        user_email = session.get('user_email')
        gender = session.get('gender')
        age = session.get('age')
        weight = session.get('weight')
        height = session.get('height')
        skill = session.get('skill')
        allergies = session.get('allergies')
        goal = session.get('goal')
        muscle_gain = session.get('muscle_gain')
        activity = session.get('activity')
        timeline = session.get('timeline')
        diet = request.form.get('diet')
        
        # Save all onboarding data to MySQL
        connection = get_db_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO onboarding (
                user_email, gender, age, weight, height, skill, allergies,
                goal, muscle_gain, activity, timeline, diet
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (
            user_email, gender, age, weight, height, skill, allergies,
            goal, muscle_gain, activity, timeline, diet
        ))
        
        connection.commit()
        cursor.close()
        connection.close()
        
        # Clear session data after saving to database
        session.pop('gender', None)
        session.pop('age', None)
        session.pop('weight', None)
        session.pop('height', None)
        session.pop('skill', None)
        session.pop('allergies', None)
        session.pop('goal', None)
        session.pop('muscle_gain', None)
        session.pop('activity', None)
        session.pop('timeline', None)
        session.pop('diet', None)
        
        return redirect(url_for('plan_summary'))
    
    return render_template('onboarding/diet.html')


# ---------------------------
# 3️⃣ PLAN SUMMARY PAGE
# ---------------------------
# from Foodimg2Ing.utils.nutrition_ai import generate_nutrition_plan

# @app.route('/plan_summary')
# def plan_summary():
#     if 'user_email' not in session:
#         flash('Session expired. Please log in again.')
#         return redirect(url_for('login'))

#     user_email = session['user_email']

#     # Check if we already have a generated plan in session
#     if 'nutrition_plan' in session and session.get('plan_user_email') == user_email:
#         # Use existing plan from session
#         plan = session['nutrition_plan']
#         macros = plan.get("macros", {})
#         recipes = plan.get("recipes", [])
        
#         # Collect ingredients from recipes for plan summary
#         ingredients = []
#         for recipe in recipes:
#             ingredients.extend(recipe.get("ingredients", []))
#         ingredients = list(set(ingredients))
        
#     else:
#         # Fetch the latest onboarding data and generate new plan
#         connection = get_db_connection()
#         cursor = connection.cursor()
#         cursor.execute("""
#             SELECT gender, age, weight, height, goal, muscle_gain, activity, timeline, allergies, diet
#             FROM onboarding 
#             WHERE user_email = %s 
#             ORDER BY id DESC 
#             LIMIT 1
#         """, (user_email,))
#         result = cursor.fetchone()
#         cursor.close()
#         connection.close()

#         if not result:
#             flash("User data not found.")
#             return redirect(url_for('onboarding_gender'))

#         # Convert tuple → dictionary
#         user_data = {
#             "gender": result[0],
#             "age": result[1],
#             "weight": result[2],
#             "height": result[3],
#             "goal": result[4],
#             "muscle_gain": result[5],
#             "activity": result[6],
#             "timeline": result[7],
#             "allergies": result[8],
#             "diet": result[9]
#         }

#         # 🔥 Call Gemini-based nutrition function
#         plan = generate_nutrition_plan(user_data)

#         # Store the plan in session for consistency
#         session['nutrition_plan'] = plan
#         session['plan_user_email'] = user_email

#         # Extract macros and recipes
#         macros = plan.get("macros", {})
#         recipes = plan.get("recipes", [])
        
#         # Collect ingredients from recipes for plan summary
#         ingredients = []
#         for recipe in recipes:
#             ingredients.extend(recipe.get("ingredients", []))
#         ingredients = list(set(ingredients))

#     # Fallback if Gemini fails
#     if not macros:
#         macros = {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
#     if not recipes:
#         recipes = []

    # # Render page with dynamic results
    # return render_template(
    #     'plan_summary.html',
    #     calories=macros.get("calories", 0),
    #     carbs=macros.get("carbs", 0),
    #     protein=macros.get("protein", 0),
    #     fats=macros.get("fats", 0),
    #     ingredients=ingredients,
    #     recipes=recipes
    # )


# ---------------------------
# 4️⃣ OTHER STATIC PAGES
# ---------------------------

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/home")
def home():
    if "user_email" not in session:
        return redirect(url_for("login"))
    return render_template("home.html")



# ---------------------------
# 5️⃣ LOGOUT
# ---------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


from flask import render_template, request
from Foodimg2Ing import app
from Foodimg2Ing.utils.generate_recipe import generate_recipe

@app.route("/meal_plan_chef", methods=["GET", "POST"])
def meal_plan_chef():
    summary = None
    plan_recipes = []

    if request.method == "POST":
        # Collect form inputs
        gender = request.form.get("gender", "male")
        age = request.form.get("age", 21)
        height = request.form.get("height", 170)
        weight = request.form.get("weight", 70)
        goal = request.form.get("goal", "Eat Healthy")
        activity = request.form.get("activity", "Moderately Active")
        diet = request.form.get("diet", "None")
        days = int(request.form.get("duration_days", 3))

        # Calculate basic nutritional info (you can enhance this)
        bmr = 10 * float(weight) + 6.25 * float(height) - 5 * float(age)
        if gender == "male":
            bmr += 5
        else:
            bmr -= 161
        
        # Adjust for activity level
        activity_multipliers = {
            "Sedentary": 1.2,
            "Lightly Active": 1.375,
            "Moderately Active": 1.55,
            "Active": 1.725,
            "Very Active": 1.9
        }
        
        tdee = bmr * activity_multipliers.get(activity, 1.55)
        
        # Adjust for goal
        if goal.lower() == "lose weight":
            calories = tdee * 0.8
        elif goal.lower() == "build muscle":
            calories = tdee * 1.1
        else:  # eat healthy
            calories = tdee

        summary = {
            "gender": gender,
            "age": age,
            "height": height,
            "weight": weight,
            "goal": goal,
            "activity": activity,
            "diet": diet,
            "days": days,
            "calories": int(calories),
            "protein": int((calories * 0.3) / 4),  # 30% from protein
            "carbs": int((calories * 0.4) / 4),    # 40% from carbs
            "fats": int((calories * 0.3) / 9)      # 30% from fats
        }

        base_prompt = f"""
        Create a healthy, unique recipe for a {age}-year-old {gender}.
        Nutritional targets: {int(calories)} calories, {summary['protein']}g protein, {summary['carbs']}g carbs, {summary['fats']}g fats.
        Goal: {goal}, Activity Level: {activity}, Diet Preference: {diet}.
        Use only whole foods; no packaged mixes.
        Make the recipe creative, delicious, and nutritionally balanced.
        """

        # Generate recipes for each day
        for day in range(1, days + 1):
            day_prompt = base_prompt + f"\nThis is for Day {day} and should be different from previous days."
            recipe = generate_recipe(day_prompt)
            
            plan_recipes.append({
                "day": day,
                "title": recipe.get("title", f"Day {day} Recipe"),
                "ingredients": recipe.get("ingredients", []),
                "directions": recipe.get("directions", [])
            })

    return render_template("meal_plan_chef.html", summary=summary, plan_recipes=plan_recipes)

from flask import render_template, request
from Foodimg2Ing.utils.generate_recipe import generate_recipe  # fixed import

@app.route('/pantry-chef', methods=['GET', 'POST'])
def pantry_chef():
    recipe = None
    if request.method == 'POST':
        meal_type = request.form.get('meal_type', '')
        cooking_time = request.form.get('cooking_time', '')
        ingredients = request.form.get('ingredients', '')

        # Build prompt for Gemini
        prompt = (
            f"Create a detailed indian recipe for {meal_type} "
            f"that takes about {cooking_time} minutes to cook. "
            f"Ingredients available: {ingredients}. "
            f"Provide a title, ingredients list with quantities, "
            f"and step-by-step cooking directions."
        )

        recipe = generate_recipe(prompt)

    return render_template('pantry_chef.html', recipe=recipe)


@app.route('/master-chef', methods=['GET', 'POST'])
def master_chef():
    recipe = None
    if request.method == 'POST':
        custom_input = request.form.get('custom_input', '')
        
        # Build prompt for the recipe model
        prompt = (
            f"Create a detailed recipe based on these preferences: {custom_input}. "
            "Provide a recipe title, ingredients list with quantities, "
            "and step-by-step cooking directions."
        )
        
        recipe = generate_recipe(prompt)
    
    return render_template('master_chef.html', recipe=recipe)


@app.route('/macros_chef', methods=['GET', 'POST'])
def macros_chef():
    recipe = None
    macros = None

    if request.method == 'POST':
        carbs = request.form.get('carbs')
        proteins = request.form.get('proteins')
        fats = request.form.get('fats')
        calories_input = request.form.get('calories')
        meal_type = request.form.get('meal_type')
        diet = request.form.get('diet')

        # Convert safely to float
        def to_float(x, default_val=0.0):
            try:
                return float(x)
            except Exception:
                return default_val

        carbs_val = to_float(carbs)
        proteins_val = to_float(proteins)
        fats_val = to_float(fats)
        calories_val = to_float(calories_input)

        # If any macro missing but calories provided → derive using default split (40/30/30)
        if (not carbs_val or not proteins_val or not fats_val) and calories_val > 0:
            from Foodimg2Ing.utils.nutrition import calculate_macros
            c, p, f = calculate_macros(calories_val)
            carbs_val = carbs_val or c
            proteins_val = proteins_val or p
            fats_val = fats_val or f

        # If calories missing → compute from macros
        if calories_val == 0:
            calories_val = round(carbs_val * 4 + proteins_val * 4 + fats_val * 9, 2)

        # ---- Build prompt for Gemini ----
        prompt = (
            f"Create a {meal_type.lower()}south indian  recipe that matches these macronutrient goals: "
            f"{int(carbs_val)}g carbohydrates, {int(proteins_val)}g protein, {int(fats_val)}g fats "
            f"(approximately {int(calories_val)} kcal). "
            f"The recipe should be {diet.lower()} friendly. "
            f"Include a clear title, a well-formatted list of ingredients with quantities, "
            f"and step-by-step cooking instructions."
        )

        # ---- Generate recipe using Gemini ----
        from Foodimg2Ing.utils.generate_recipe import generate_recipe
        recipe = generate_recipe(prompt)

        # ---- Prepare macro summary ----
        macros = {
            'carbs': str(int(carbs_val)),
            'proteins': str(int(proteins_val)),
            'fats': str(int(fats_val)),
            'calories': int(calories_val),
            'meal_type': meal_type,
            'diet': diet
        }

    else:
        macros = {
            'carbs': '',
            'proteins': '',
            'fats': '',
            'calories': '',
            'meal_type': '',
            'diet': ''
        }

    return render_template('macros_chef.html', recipe=recipe, macros=macros)


@app.route('/photo_chef', methods=['GET', 'POST'])
def photo_chef():
    uploaded_image = None
    recipe_list_to_return = []

    if request.method == 'POST':
        file = request.files.get('image')
        if file:
            upload_path = os.path.join('static', 'uploads', file.filename)
            file.save(upload_path)
            uploaded_image = base64.b64encode(file.read()).decode('ascii')

            # Get structured recipes
            recipe_list_to_return = generate_recipe_from_image(upload_path)

    return render_template(
        'photo_chef.html',
        uploaded_image=uploaded_image,
        recipe_list_to_return=recipe_list_to_return[:4],
        similar_recipe_list=recipe_list_to_return[4:10]
    )


# from Foodimg2Ing.utils.nutrition_ai import generate_nutrition_plan
# import hashlib

# @app.route('/plan_summary')
# def plan_summary():
#     if 'user_email' not in session:
#         flash('Session expired. Please log in again.')
#         return redirect(url_for('login'))

#     user_email = session['user_email']

#     # Fetch the latest onboarding data
#     connection = get_db_connection()
#     cursor = connection.cursor()
#     cursor.execute("""
#         SELECT gender, age, weight, height, goal, muscle_gain, activity, timeline, allergies, diet
#         FROM onboarding 
#         WHERE user_email = %s 
#         ORDER BY id DESC 
#         LIMIT 1
#     """, (user_email,))
#     result = cursor.fetchone()
#     cursor.close()
#     connection.close()

#     if not result:
#         flash("User data not found.")
#         return redirect(url_for('onboarding_gender'))

#     # Convert tuple → dictionary
#     user_data = {
#         "gender": result[0],
#         "age": result[1],
#         "weight": result[2],
#         "height": result[3],
#         "goal": result[4],
#         "muscle_gain": result[5],
#         "activity": result[6],
#         "timeline": result[7],
#         "allergies": result[8],
#         "diet": result[9]
#     }

#     # Create a unique key for this user's data
#     user_data_str = f"{user_email}_{str(user_data)}"
#     user_hash = hashlib.md5(user_data_str.encode()).hexdigest()

#     # Check if we need to generate a new plan
#     current_user_hash = session.get('current_user_hash')
    
#     if current_user_hash != user_hash or 'nutrition_plan' not in session:
#         # Generate new plan - either new user or data changed
#         plan = generate_nutrition_plan(user_data)
        
#         # Store the plan and user hash in session
#         session['nutrition_plan'] = plan
#         session['current_user_hash'] = user_hash
#         session['plan_user_email'] = user_email
        
#         print(f"🔁 Generated NEW plan for user: {user_email}")
#     else:
#         # Use existing plan from session
#         plan = session['nutrition_plan']
#         print(f"✅ Using EXISTING plan for user: {user_email}")

#     # Extract macros and recipes
#     macros = plan.get("macros", {})
#     recipes = plan.get("recipes", [])

#     # Fallback if Gemini fails
#     if not macros:
#         macros = {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
#     if not recipes:
#         recipes = []

#     # Render page with dynamic results
#     return render_template(
#         'plan_summary.html',
#         calories=macros.get("calories", 0),
#         carbs=macros.get("carbs", 0),
#         protein=macros.get("protein", 0),
#         fats=macros.get("fats", 0),
#         recipes=recipes
#     )

@app.route('/suggest_recipes', methods=['GET', 'POST'])
def suggest_recipes():
    user_email = session.get('user_email')
    if not user_email:
        flash("Please log in first.")
        return redirect(url_for('login'))

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    # -------------------- Fetch onboarding --------------------
    cursor.execute("""
        SELECT height, weight, goal, allergies, muscle_gain, skill, timeline
        FROM onboarding
        WHERE user_email = %s
        ORDER BY created_at DESC
        LIMIT 1
    """, (user_email,))
    user_data = cursor.fetchone()

    if not user_data:
        conn.close()
        flash("No onboarding data found.")
        return redirect(url_for('plan_summary'))

    height = user_data['height']
    weight = user_data['weight']
    goal = user_data['goal']
    allergies = user_data['allergies']
    skill = user_data['skill']
    timeline = user_data['timeline']

    try:
        num_weeks = int(str(timeline).split()[0])
    except Exception:
        num_weeks = 1

    week = int(request.args.get('week', 1))
    day = int(request.args.get('day', 1))

    # -------------------- Check existing meals --------------------
    cursor.execute("""
        SELECT *
        FROM meal_plan_tracking
        WHERE user_email=%s AND week_number=%s AND day_number=%s
        ORDER BY FIELD(meal_type,'breakfast','lunch','dinner','snack')
    """, (user_email, week, day))
    existing_meals = cursor.fetchall()

    meals_per_day = ['breakfast', 'lunch', 'dinner', 'snack']
    daily_plan = {}

    # ==========================================================
    # 🚀 GENERATE & STORE (ONLY ONCE)
    # ==========================================================
    if not existing_meals:
        print(f"⚡ Generating recipes for Week {week}, Day {day}")

        for meal in meals_per_day:
            prompt = f"""
            You are a certified Indian nutritionist.

            Create a healthy {meal} South Indian recipe for:
            Height: {height} cm
            Weight: {weight} kg
            Goal: {goal}
            Allergies: {allergies or "None"}
            Skill level: {skill or "Beginner"}

            STRICT FORMAT:

            Meal: {meal}
            Title: Recipe Name

            Macros:
            Calories: <number> kcal
            Protein: <number> g
            Carbs: <number> g
            Fats: <number> g

            Ingredients:
            - item with quantity
            - item with quantity

            Directions:
            1. Step one
            2. Step two
            3. Step three
            """

            recipe = generate_recipe(prompt)

            # ---------- Safe extraction ----------
            title = safe_sql_text(recipe.get('title'), "Untitled Recipe", 200)
            ingredients = safe_sql_text(recipe.get('ingredients'))
            directions = safe_sql_text(recipe.get('directions'))

            macros = recipe.get("macros", {})
            calories = int(macros.get("calories", 0))
            protein = int(macros.get("protein", 0))
            carbs = int(macros.get("carbs", 0))
            fats = int(macros.get("fats", 0))

            cursor.execute("""
                INSERT INTO meal_plan_tracking
                (user_email, week_number, day_number, meal_type,
                 recipe_title, ingredients, directions,
                 calories, protein, carbs, fats)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                user_email,
                week,
                day,
                meal,
                title,
                ingredients,
                directions,
                calories,
                protein,
                carbs,
                fats
            ))

        conn.commit()
        conn.close()

        flash(f"✅ Recipes generated for Week {week}, Day {day}")
        return redirect(url_for('suggest_recipes', week=week, day=day))

    # ==========================================================
    # 📦 LOAD FROM DB (NO GEMINI CALL)
    # ==========================================================
    for meal in existing_meals:
        daily_plan[meal['meal_type']] = {
            'id': meal['id'],
            'title': meal['recipe_title'],
            'ingredients': meal['ingredients'],
            'directions': meal['directions'],
            'calories': meal['calories'],
            'protein': meal['protein'],
            'carbs': meal['carbs'],
            'fats': meal['fats'],
            'eaten': meal.get('eaten', False)
        }

    conn.close()

    # -------------------- Navigation --------------------
    next_day = day + 1
    next_week = week
    if next_day > 7:
        next_day = 1
        next_week += 1

    more_days = next_week <= num_weeks

    return render_template(
        'suggest_recipes.html',
        week=week,
        day=day,
        meals=daily_plan,
        next_week=next_week,
        next_day=next_day,
        more_days=more_days,
        timeline=timeline
    )


from Foodimg2Ing.utils.nutrition_ai import generate_nutrition_plan

@app.route('/plan_summary')
def plan_summary():
    if 'user_email' not in session:
        flash("Session expired. Please login again.")
        return redirect(url_for('login'))

    user_email = session['user_email']

    # ------------------ 1️⃣ Fetch onboarding ------------------
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT gender, age, weight, height, goal, muscle_gain, activity, timeline, allergies, diet
        FROM onboarding
        WHERE user_email = %s
        ORDER BY id DESC
        LIMIT 1
    """, (user_email,))
    row = cursor.fetchone()

    if not row:
        cursor.close()
        conn.close()
        flash("Please complete onboarding first.")
        return redirect(url_for('onboarding_gender'))

    user_data = {
        "gender": row[0],
        "age": row[1],
        "weight": row[2],
        "height": row[3],
        "goal": row[4],
        "muscle_gain": row[5],
        "activity": row[6],
        "timeline": row[7],
        "allergies": row[8],
        "diet": row[9]
    }

    current_hash = build_user_hash(user_data)

    # ------------------ 2️⃣ Check stored plan ------------------
    cursor.execute("""
        SELECT calories, carbs, protein, fats, data_hash
        FROM nutrition_plan
        WHERE user_email = %s
    """, (user_email,))
    saved_plan = cursor.fetchone()

    # ------------------ 3️⃣ Decide reuse vs regenerate ----------
    if saved_plan and saved_plan[4] == current_hash:
        # ✅ Use stored plan
        calories, carbs, protein, fats = saved_plan[:4]
        print("✅ Using stored nutrition plan")

    else:
        # 🔁 Generate new plan
        print("🔁 Generating new nutrition plan")
        plan = generate_nutrition_plan(user_data)

        macros = plan.get("macros", {})
        calories = int(macros.get("calories", 0))
        carbs = int(macros.get("carbs", 0))
        protein = int(macros.get("protein", 0))
        fats = int(macros.get("fats", 0))

        # Upsert into DB
        cursor.execute("""
            INSERT INTO nutrition_plan (user_email, calories, carbs, protein, fats, data_hash)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                calories = VALUES(calories),
                carbs = VALUES(carbs),
                protein = VALUES(protein),
                fats = VALUES(fats),
                data_hash = VALUES(data_hash),
                created_at = CURRENT_TIMESTAMP
        """, (user_email, calories, carbs, protein, fats, current_hash))

        conn.commit()

    cursor.close()
    conn.close()

    # ------------------ 4️⃣ Render ------------------
    return render_template(
        'plan_summary.html',
        calories=calories,
        carbs=carbs,
        protein=protein,
        fats=fats
    )

@app.route('/clear_plan')
def clear_plan():
    """Clear stored nutrition plan to force regeneration"""
    session.pop('nutrition_plan', None)
    session.pop('current_user_hash', None)
    session.pop('plan_user_email', None)
    flash("Plan cleared. New plan will be generated.")
    return redirect(url_for('plan_summary'))

@app.route('/regenerate_plan')
def regenerate_plan():
    """Force regeneration of nutrition plan"""
    session.pop('nutrition_plan', None)
    session.pop('current_user_hash', None)
    flash("Generating new personalized plan...")
    return redirect(url_for('plan_summary'))

@app.route('/clear_nutrition_plan')
def clear_nutrition_plan():
    """Clear stored nutrition plan to force regeneration"""
    session.pop('nutrition_plan', None)
    session.pop('plan_user_email', None)
    flash("Nutrition plan cleared. New plan will be generated.")
    return redirect(url_for('plan_summary'))


@app.route('/liked_recipes')
def liked_recipes():
    if 'user_email' not in session:
        flash('Please log in first.')
        return redirect(url_for('login'))
    
    # Get liked recipes from localStorage (in real app, this would be from database)
    # For now, we'll just render a template
    return render_template('liked_recipes.html')


@app.route('/mark_eaten/<int:meal_id>', methods=['POST'])
def mark_eaten(meal_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE meal_plan_tracking SET eaten = TRUE WHERE id = %s", (meal_id,))
    conn.commit()
    conn.close()
    flash("✅ Meal marked as eaten!")
    return redirect(url_for('suggest_recipes'))
@app.route('/regenerate_meal/<int:meal_id>', methods=['POST'])
def regenerate_meal(meal_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT meal_type, user_email FROM meal_plan_tracking WHERE id = %s", (meal_id,))
    meal_type, user_email = cursor.fetchone()

    # Fetch user info
    cursor.execute("SELECT height, weight, goal, allergies, skill FROM onboarding WHERE user_email=%s ORDER BY id DESC LIMIT 1", (user_email,))
    user = cursor.fetchone()
    conn.close()

    height, weight, goal, allergies, skill = user
    prompt = f"Regenerate a new {meal_type} recipe for {goal} avoiding {allergies}."
    recipe = generate_recipe(prompt)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE meal_plan_tracking
        SET recipe_title=%s, ingredients=%s, directions=%s, eaten=FALSE
        WHERE id=%s
    """, (recipe['title'], recipe['ingredients'], recipe['directions'], meal_id))
    conn.commit()
    conn.close()

    flash(f"🔄 {meal_type.capitalize()} recipe regenerated successfully!")
    return redirect(url_for('suggest_recipes'))

@app.route('/generate_day/<int:week>/<int:day>', methods=['POST'])
def generate_day(week, day):
    user_email = session.get('user_email')
    if not user_email:
        flash("Login required")
        return redirect(url_for('login'))

    # Fetch latest onboarding data
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT height, weight, goal, allergies, skill
        FROM onboarding
        WHERE user_email=%s ORDER BY id DESC LIMIT 1
    """, (user_email,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        flash("User data missing")
        return redirect(url_for('plan_summary'))

    height, weight, goal, allergies, skill = user
    meals = ['breakfast', 'lunch', 'dinner', 'snack']
    conn = get_db_connection()
    cursor = conn.cursor()

    for meal in meals:
        prompt = f"""
        Generate a {meal} recipe for a {goal} user (height {height}cm, weight {weight}kg)
        avoiding {allergies}. Format:
        title: ...
        ingredients: ...
        directions: ...
        """
        recipe = generate_recipe(prompt)
        cursor.execute("""
            INSERT INTO meal_plan_tracking
            (user_email, week_number, day_number, meal_type, recipe_title, ingredients, directions)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (user_email, week, day, meal,
              recipe['title'], recipe['ingredients'], recipe['directions']))
    conn.commit()
    conn.close()
    flash(f"✅ Day {day} recipes generated successfully!")
    return redirect(url_for('suggest_recipes', week=week, day=day))


import hashlib

def build_user_hash(user_data: dict) -> str:
    normalized = "|".join(str(user_data[k]) for k in sorted(user_data.keys()))
    return hashlib.sha256(normalized.encode()).hexdigest()

# from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify

# @app.route('/api/today_nutrition')
# def today_nutrition():
#     if 'user_email' not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     conn = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="password",
#         database="finalyear",
#         cursorclass=pymysql.cursors.DictCursor
#     )
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT
#             ROUND(COALESCE(SUM(f.calories * l.quantity), 0), 0) AS calories,
#             ROUND(COALESCE(SUM(f.protein * l.quantity), 0), 1) AS protein,
#             ROUND(COALESCE(SUM(f.carbs * l.quantity), 0), 1) AS carbs,
#             ROUND(COALESCE(SUM(f.fat * l.quantity), 0), 1) AS fat,
#             ROUND(COALESCE(SUM(f.fibre * l.quantity), 0), 1) AS fibre
#         FROM daily_food_log l
#         JOIN food_items f ON f.id = l.food_id
#         WHERE l.user_email = %s
#           AND l.log_date = CURDATE()
#     """, (session['user_email'],))

#     data = cursor.fetchone()
#     cursor.close()
#     conn.close()

#     return jsonify(data)

# @app.route('/api/search_food')
# def search_food():
#     if 'user_email' not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     q = request.args.get('q', '')

#     conn = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="password",
#         database="finalyear",
#         cursorclass=pymysql.cursors.DictCursor
#     )
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT id, recipe_name, calories, protein, carbs, fat, fibre
#         FROM food_items
#         WHERE recipe_name LIKE %s
#     """, (f"%{q}%",))

#     foods = cursor.fetchall()

#     cursor.close()
#     conn.close()

#     return jsonify(foods)

# @app.route('/api/add_food', methods=['POST'])
# def add_food():
#     if 'user_email' not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     data = request.json

#     conn = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="password",
#         database="finalyear",
#         cursorclass=pymysql.cursors.DictCursor
#     )
#     cursor = conn.cursor()

#     cursor.execute("""
#         INSERT INTO daily_food_log
#         (user_email, food_id, meal_type, quantity, log_date)
#         VALUES (%s, %s, %s, %s, CURDATE())
#     """, (
#         session['user_email'],
#         data['food_id'],
#         data['meal_type'],
#         data.get('quantity', 1)
#     ))

#     conn.commit()
#     cursor.close()
#     conn.close()

#     return jsonify({"success": True})



# @app.route('/api/nutrition_summary')
# def nutrition_summary():
#     if 'user_email' not in session:
#         return jsonify({}), 401

#     conn = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="password",
#         database="finalyear",
#         cursorclass=pymysql.cursors.DictCursor
#     )
#     cursor = conn.cursor()

#     # 🔹 TARGETS (from YOUR nutrition_plan table)
#     cursor.execute("""
#         SELECT
#             calories,
#             protein,
#             carbs,
#             fats
#         FROM nutrition_plan
#         WHERE user_email = %s
#         ORDER BY created_at DESC
#         LIMIT 1
#     """, (session['user_email'],))
#     target = cursor.fetchone() or {}

#     # 🔹 CONSUMED (today)
#     cursor.execute("""
#         SELECT
#             ROUND(SUM(f.calories * l.quantity), 0) AS calories,
#             ROUND(SUM(f.protein * l.quantity), 1) AS protein,
#             ROUND(SUM(f.carbs * l.quantity), 1) AS carbs,
#             ROUND(SUM(f.fat * l.quantity), 1) AS fats
#         FROM daily_food_log l
#         JOIN food_items f ON f.id = l.food_id
#         WHERE l.user_email = %s
#           AND l.log_date = CURDATE()
#     """, (session['user_email'],))
#     consumed = cursor.fetchone() or {}

#     cursor.close()
#     conn.close()

#     return jsonify({
#         "target": target,
#         "consumed": consumed
#     })
from flask import render_template, request, session, redirect, url_for, flash, jsonify
from Foodimg2Ing import app
import pymysql
from datetime import date

@app.route('/api/today_nutrition')
def today_nutrition():
    if 'user_email' not in session:
        return jsonify({}), 401

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            ROUND(calories,0) calories,
            ROUND(protein,1) protein,
            ROUND(carbs,1) carbs,
            ROUND(fat,1) fat,
            ROUND(fibre,1) fibre
        FROM daily_nutrition_totals
        WHERE user_email = %s
          AND log_date = CURDATE()
    """, (session['user_email'],))

    data = cursor.fetchone() or {
        "calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fibre": 0
    }

    cursor.close()
    conn.close()

    return jsonify(data)

@app.route('/api/search_food')
def search_food():
    if 'user_email' not in session:
        return jsonify({"error": "Not logged in"}), 401

    q = request.args.get('q', '').strip()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            recipe_name,
            ROUND(calories, 0) calories,
            ROUND(protein, 1) protein,
            ROUND(carbs, 1) carbs,
            ROUND(fat, 1) fat,
            ROUND(fibre, 1) fibre
        FROM food_items
        WHERE recipe_name LIKE %s
        LIMIT 10
    """, (f"%{q}%",))

    foods = cursor.fetchall()
    conn.close()

    # ✅ ADD IMAGE URL FOR EACH FOOD
    for food in foods:
        name = food["recipe_name"] \
            .lower() \
            .replace("&", "") \
            .replace("(", "") \
            .replace(")", "") \
            .replace(",", "") \
            .replace("  ", " ") \
            .replace(" ", "-")

        food["image_url"] = f"https://spoonacular.com/recipeImages/{name}-312x231.jpg"

    return jsonify(foods)


# @app.route('/api/add_food', methods=['POST'])
# def add_food():
#     if 'user_email' not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     data = request.json
#     user = session['user_email']
#     food_id = data['food_id']
#     qty = float(data.get('quantity', 1))
#     meal_type = data['meal_type']

#     conn = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="password",
#         database="finalyear",
#         cursorclass=pymysql.cursors.DictCursor
#     )
#     cursor = conn.cursor()

#     # 1️⃣ Insert raw food log
#     cursor.execute("""
#         INSERT INTO daily_food_log
#         (user_email, food_id, meal_type, quantity, log_date)
#         VALUES (%s, %s, %s, %s, CURDATE())
#     """, (user, food_id, meal_type, qty))

#     # 2️⃣ Get nutrition of this food
#     cursor.execute("""
#         SELECT calories, protein, carbs, fat, fibre
#         FROM food_items
#         WHERE id = %s
#     """, (food_id,))
#     food = cursor.fetchone()

#     cal = food['calories'] * qty
#     pro = food['protein'] * qty
#     carb = food['carbs'] * qty
#     fat = food['fat'] * qty
#     fib = food['fibre'] * qty

#     # 3️⃣ Update or insert daily totals
#     cursor.execute("""
#         INSERT INTO daily_nutrition_totals
#         (user_email, log_date, calories, protein, carbs, fat, fibre)
#         VALUES (%s, CURDATE(), %s, %s, %s, %s, %s)
#         ON DUPLICATE KEY UPDATE
#             calories = calories + %s,
#             protein  = protein  + %s,
#             carbs    = carbs    + %s,
#             fat      = fat      + %s,
#             fibre    = fibre    + %s
#     """, (
#         user, cal, pro, carb, fat, fib,
#         cal, pro, carb, fat, fib
#     ))

#     conn.commit()
#     cursor.close()
#     conn.close()

#     return jsonify({"success": True})

@app.route('/api/add_food', methods=['POST'])
def add_food():
    if 'user_email' not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.json
    user = session['user_email']
    food_id = data['food_id']
    qty = float(data.get('quantity', 1))
    meal_type = data['meal_type']
    log_date = data.get('log_date')  # ✅ new: frontend can send selected date
    from datetime import date
    if not log_date:
        log_date = date.today().isoformat()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    # 1️⃣ Insert raw food log for correct date
    cursor.execute("""
        INSERT INTO daily_food_log
        (user_email, food_id, meal_type, quantity, log_date)
        VALUES (%s, %s, %s, %s, %s)
    """, (user, food_id, meal_type, qty, log_date))

    # 2️⃣ Get nutrition data for this food
    cursor.execute("SELECT calories, protein, carbs, fat, fibre FROM food_items WHERE id = %s", (food_id,))
    food = cursor.fetchone()

    cal = food['calories'] * qty
    pro = food['protein'] * qty
    carb = food['carbs'] * qty
    fat = food['fat'] * qty
    fib = food['fibre'] * qty

    # 3️⃣ Update daily totals for this specific date (not CURDATE)
    cursor.execute("""
        INSERT INTO daily_nutrition_totals
        (user_email, log_date, calories, protein, carbs, fat, fibre)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            calories = calories + VALUES(calories),
            protein  = protein  + VALUES(protein),
            carbs    = carbs    + VALUES(carbs),
            fat      = fat      + VALUES(fat),
            fibre    = fibre    + VALUES(fibre)
    """, (user, log_date, cal, pro, carb, fat, fib))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"success": True})




from datetime import date as dt

# --- DAILY SUMMARY FOR HOME ---
@app.route('/api/nutrition_summary')
def nutrition_summary():
    if 'user_email' not in session:
        return jsonify({}), 401

    user_email = session['user_email']
    today = dt.today().isoformat()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    # 🎯 Fetch target
    cursor.execute("""
        SELECT calories, protein, carbs, fats AS fat
        FROM nutrition_plan
        WHERE user_email = %s
        ORDER BY created_at DESC
        LIMIT 1
    """, (user_email,))
    target = cursor.fetchone() or {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}

    # 🍽 Fetch consumed for today only
    cursor.execute("""
        SELECT 
            COALESCE(ROUND(SUM(f.calories * l.quantity),0),0) AS calories,
            COALESCE(ROUND(SUM(f.protein * l.quantity),1),0) AS protein,
            COALESCE(ROUND(SUM(f.carbs * l.quantity),1),0) AS carbs,
            COALESCE(ROUND(SUM(f.fat * l.quantity),1),0) AS fat
        FROM daily_food_log l
        JOIN food_items f ON f.id = l.food_id
        WHERE l.user_email = %s AND l.log_date = %s
    """, (user_email, today))
    consumed = cursor.fetchone() or {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}

    cursor.close()
    conn.close()

    return jsonify({
        "target": target,
        "consumed": consumed
    })

from Foodimg2Ing import app
from flask import render_template, session, redirect, url_for

@app.route('/add-food')
def add_food_page():
    if 'user_email' not in session:
        return redirect(url_for('login'))
    return render_template('add_food.html')


@app.route('/api/meals_by_date')
def meals_by_date():
    if 'user_email' not in session:
        return jsonify({"error": "Not logged in"}), 401

    date_str = request.args.get('date')
    if not date_str:
        from datetime import date
        date_str = date.today().isoformat()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            l.meal_type,
            f.recipe_name,
            ROUND(f.calories * l.quantity, 0) AS calories,
            ROUND(f.protein * l.quantity, 1) AS protein,
            ROUND(f.carbs * l.quantity, 1) AS carbs,
            ROUND(f.fat * l.quantity, 1) AS fat
        FROM daily_food_log l
        JOIN food_items f ON f.id = l.food_id
        WHERE l.user_email = %s
          AND l.log_date = %s
        ORDER BY FIELD(l.meal_type, 'Breakfast', 'Morning Snack', 'Lunch', 'Evening Snack', 'Dinner')
    """, (session['user_email'], date_str))

    meals = cursor.fetchall()
    cursor.close()
    conn.close()

    # Group by meal_type
    grouped = {}
    for m in meals:
        meal_type = m['meal_type']
        if meal_type not in grouped:
            grouped[meal_type] = []
        grouped[meal_type].append(m)

    return jsonify(grouped)


# -------------------------------
# 📊 Nutrition Summary by Date
# -------------------------------
@app.route('/api/nutrition_summary_by_date')
def nutrition_summary_by_date():
    if 'user_email' not in session:
        return jsonify({}), 401

    user_email = session['user_email']
    date_str = request.args.get('date')
    if not date_str:
        date_str = dt.today().isoformat()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="password",
        database="finalyear",
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT calories, protein, carbs, fats AS fat
        FROM nutrition_plan
        WHERE user_email = %s
        ORDER BY created_at DESC
        LIMIT 1
    """, (user_email,))
    target = cursor.fetchone() or {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}

    cursor.execute("""
        SELECT 
            COALESCE(ROUND(SUM(f.calories * l.quantity),0),0) AS calories,
            COALESCE(ROUND(SUM(f.protein * l.quantity),1),0) AS protein,
            COALESCE(ROUND(SUM(f.carbs * l.quantity),1),0) AS carbs,
            COALESCE(ROUND(SUM(f.fat * l.quantity),1),0) AS fat
        FROM daily_food_log l
        JOIN food_items f ON f.id = l.food_id
        WHERE l.user_email = %s AND l.log_date = %s
    """, (user_email, date_str))
    consumed = cursor.fetchone() or {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}

    cursor.close()
    conn.close()

    return jsonify({
        "target": target,
        "consumed": consumed
    })

def get_food_image(recipe_name):
    name = recipe_name.lower().replace(" ", "-")
    return f"https://spoonacular.com/recipeImages/{name}-312x231.jpg"
