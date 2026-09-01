# 🍳 Recipe AI — AI-Powered Recipe & Nutrition Platform

**Recipe AI** is a full-stack AI-powered recipe and nutrition platform built with **Python Flask**. The application helps users discover and generate personalized recipes, create meal plans, track daily nutrition, and get recipe recommendations from food images.

The project combines **Computer Vision, Machine Learning, Natural Language Processing, and Web Development** into a single personalized food and wellness platform.

---

## Features

### 👤 Personalized Onboarding

A multi-step onboarding wizard collects user information to personalize recipe and nutrition recommendations.

**Onboarding Flow:**

`Gender → Age → Weight → Height → Allergies  → Goal → Activity → Plan`

The collected information is used for calorie, nutrition, and meal-plan calculations.

---

### 👨‍🍳 Five Recipe Generation Modes

#### 🥕 PantryChef

Generate recipes using ingredients already available in your pantry.

* Select meal type
* Select cooking time
* Enter available ingredients
* Receive a personalized recipe

#### 👨‍🍳 MasterChef

A flexible recipe generator for custom food requirements.

Users can specify:

* Cuisine
* Dietary preferences
* Cooking style
* Ingredients
* Custom recipe requirements

#### 💪 MacrosChef

Generate recipes based on specific nutritional targets.

Users can provide:

* Carbohydrates
* Protein
* Fat
* Calories
* Meal type
* Diet preference

The application also calculates calories from macronutrients using standard calorie conversion factors.

#### 📅 MealPlanChef

Creates personalized multi-day meal plans based on:

* Age
* Gender
* Height
* Weight
* Activity level
* Fitness goal
* Diet preference
* Plan duration

The application calculates:

**BMR → TDEE → Goal-based calorie target → Daily meal plan**

The **Mifflin-St Jeor equation** is used for BMR calculation, followed by activity-based TDEE estimation.

#### 📸 PhotoChef

The core computer-vision feature of the project.

Users upload a food image and the system identifies visually similar dishes from a recipe dataset.

**Pipeline:**

<img width="1739" height="781" alt="image" src="https://github.com/user-attachments/assets/3ca07464-8a9b-44ae-b755-586e485d1b1f" />


---

## 🥗 Nutrition Tracking

Recipe AI also provides a nutrition-tracking dashboard where users can record their daily meals.

### Meal Categories

* Breakfast
* Morning Snack
* Lunch
* Evening Snack
* Dinner

Users can search for food items, add them to their daily log, and monitor their nutritional intake.

### Nutrition Dashboard

The dashboard displays:

* Daily calories
* Protein
* Carbohydrates
* Fat
* Nutrition progress
* Daily targets

An interactive progress indicator provides visual feedback based on the user's calorie consumption.

---

## 🍱 Recipe & Nutrition Dataset

The project uses an Indian food recipe dataset containing **700+ recipes**.

A preprocessing pipeline combines recipe information with an ingredient-nutrition lookup table.

### Processing Pipeline

```text
Indian Food Dataset
        +
Ingredient Nutrition Data
        ↓
Data Cleaning
        ↓
Ingredient Matching
        ↓
Nutrition Calculation
        ↓
Final Recipe Dataset
```

The resulting dataset contains nutritional information such as:

* Calories
* Protein
* Carbohydrates
* Fat
* Fibre

---

## 🧠 Computer Vision Approach

The PhotoChef feature uses **ResNet50** as a pretrained feature extractor.

Instead of directly classifying an image into a single food category, the system performs **content-based image retrieval**.

### How it works

1. Upload a food image.
2. Load and preprocess the image.
3. Extract a feature embedding using ResNet50.
4. Compare the embedding with precomputed image embeddings.
5. Calculate cosine similarity.
6. Rank images based on similarity.
7. Retrieve corresponding recipe names.
8. Display the most relevant recipes.

This approach allows the application to recommend visually similar dishes from the available recipe database.

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │      User           │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Flask Web Server   │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
        ┌───────────┐    ┌───────────┐    ┌────────────┐
        │ Recipe    │    │ Nutrition │    │ PhotoChef  │
        │ Features  │    │ Tracker   │    │ CV Module  │
        └─────┬─────┘    └─────┬─────┘    └─────┬──────┘
              │                │                │
              ▼                ▼                ▼
        ┌────────────────────────────────────────────┐
        │              Application Logic              │
        └─────────────────────┬──────────────────────┘
                              │
                 ┌────────────┴────────────┐
                 │                         │
                 ▼                         ▼
          ┌──────────────┐         ┌───────────────┐
          │    MySQL     │         │ Recipe / ML   │
          │   Database   │         │    Dataset    │
          └──────────────┘         └───────────────┘
```

---

## 🛠️ Tech Stack

### Backend

* Python
* Flask
* Jinja2
* PyMySQL
* MySQL
* python-dotenv

### Machine Learning & Computer Vision

* Python
* TensorFlow
* Keras
* PyTorch
* ResNet50
* NumPy
* Pandas
* Cosine Similarity

### Frontend

* HTML5
* CSS3
* JavaScript
* Tailwind CSS
* Bootstrap 5
* Font Awesome

### Database

* MySQL

---

## 🔐 Authentication

The application includes:

* User registration
* User login
* Flask session-based authentication
* Session expiration
* Personalized user data

Users can also maintain a collection of their favorite recipes using browser local storage.

> **Note:** Authentication security can be further improved by implementing password hashing and a dedicated authentication library.

---

## ❤️ Liked Recipes

Users can save their favorite recipes without requiring an additional database table.

Recipes are stored in **browser localStorage** as JSON objects.

Users can:

* ❤️ Like recipes
* 📋 View saved recipes
* 🗑️ Remove recipes
* 🖨️ Print recipes
* 📥 Download recipes

---

## 📊 Nutrition Calculation

The application uses standard nutritional calculations to estimate calorie requirements.

### BMR

The **Mifflin-St Jeor equation** is used to estimate Basal Metabolic Rate.

### TDEE

TDEE = BMR × Activity Multiplier


## ⚡ Key Technical Highlights

### 1. Stateful Onboarding

Flask sessions temporarily store information between onboarding steps and save the complete profile to MySQL after the final step.

### 2. Content-Based Image Retrieval

ResNet50 extracts image embeddings, which are compared using cosine similarity against precomputed food-image embeddings.

### 3. Personalized Nutrition

BMR and TDEE calculations allow meal plans and nutrition targets to be customized according to user characteristics and goals.

### 4. Database Optimization

Daily nutrition totals are maintained separately from individual food logs to make dashboard reads faster.

### 5. Recipe Caching

Generated meal-plan recipes are persisted so that previously generated recipes can be reused instead of being regenerated on every page refresh.

### 6. Responsive Conversational UI

The recipe generators use a common conversational interaction pattern instead of traditional large forms, providing a more engaging user experience.

---

This project is developed for **academic and educational purposes**.
