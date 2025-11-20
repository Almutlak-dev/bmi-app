import streamlit as st

# Activity level factors (string keys because input() gives strings)
activity_factors = {
    "1": 1.2,      # Very low
    "2": 1.375,    # Light
    "3": 1.55,     # Moderate
    "4": 1.725,    # Very active
    "5": 1.9       # Super active
}

# =========== BMI FUNCTIONS ===========

def calculate_bmi(weight, height_cm):
    """Calculate BMI from weight (kg) and height (cm)."""
    to_meter = lambda h: h / 100  # lambda to convert cm to m
    height_m = to_meter(height_cm)
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)

def classify_bmi(bmi):
    """Classify BMI value."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

# =========== BMR FUNCTION ===========

def calculate_bmr(weight, height_cm, age, gender):
    """
    Calculate BMR using Mifflin-St Jeor:
    M: 10w + 6.25h - 5a + 5
    F: 10w + 6.25h - 5a - 161
    gender must be 'M' or 'F'
    """
    if gender == "M":
        bmr = 10 * weight + 6.25 * height_cm - 5 * age + 5
    elif gender == "F":
        bmr = 10 * weight + 6.25 * height_cm - 5 * age - 161
    else:
        return None
    return bmr

# =========== GOAL & MACROS FUNCTIONS ===========

def adjust_calories_for_goal(tdee, goal):
    goal = goal.strip().lower()

    if goal == "gain":
        target = tdee + 300
    elif goal == "lose":
        target = tdee - 300
    else:
        target = tdee

    return target

def split_macros(calories, goal):
    goal = goal.strip().lower()

    if goal == "gain":
        protein_pct = 0.25
        carbs_pct   = 0.50
        fat_pct     = 0.25
    elif goal == "lose":
        protein_pct = 0.35
        carbs_pct   = 0.30
        fat_pct     = 0.35
    else:  # maintain
        protein_pct = 0.30
        carbs_pct   = 0.40
        fat_pct     = 0.30

    protein_cal = calories * protein_pct
    carbs_cal   = calories * carbs_pct
    fat_cal     = calories * fat_pct

    # 1g protein = 4 kcal
    # 1g carbs   = 4 kcal
    # 1g fat     = 9 kcal
    protein_g = round(protein_cal / 4, 1)
    carbs_g   = round(carbs_cal / 4, 1)
    fat_g     = round(fat_cal / 9, 1)

    macros = {
        "protein": protein_g,
        "carbs": carbs_g,
        "fat": fat_g
    }
    return macros

def round_two(value):
    return round(value, 2)

def print_report(bmi, bmi_category, bmr, target_calories, macros):
    print("\n===== Health Report =====")
    print(f"BMI: {round_two(bmi)}")
    print(f"BMI Category: {bmi_category}")
    print(f"BMR (approx): {round_two(bmr)} kcal/day")
    print(f"Target Calories: {round_two(target_calories)} kcal/day")
    print("\nMacros per day (grams):")
    for macro_name, grams in macros.items():
        print(f"- {macro_name.capitalize()}: {grams} g")
    print("=========================\n")

# =========== STREAMLIT MAIN ===========

st.set_page_config(page_title="Calorie Calculator", layout="wide")
st.title("🏋️ BMI & Daily Calorie Calculator")
st.markdown("---")

# User Input Section
col1, col2 = st.columns(2)

with col1:
    gender_display = st.selectbox("Gender", ["Male", "Female"])
    gender = "M" if gender_display == "Male" else "F"
    age = st.number_input("Age", min_value=1, max_value=120, value=25)
    weight = st.number_input("Weight (kg)", min_value=1.0, value=70.0)

with col2:
    height = st.number_input("Height (cm)", min_value=50.0, value=175.0)
    activity_display = st.selectbox("Activity Level", [
        "Very Low Activity",
        "Light Activity", 
        "Moderate Activity",
        "High Activity",
        "Athlete Level"
    ])
    # Map display text to activity factor key
    activity_map = {
        "Very Low Activity": "1",
        "Light Activity": "2",
        "Moderate Activity": "3",
        "High Activity": "4",
        "Athlete Level": "5"
    }
    level = activity_map[activity_display]
    
    goal_display = st.selectbox("Fitness Goal", ["Gain", "Lose", "Maintain"])
    goal = goal_display.lower()

# Calculate Button
if st.button("Calculate", type="primary", use_container_width=True):
    # Calculate BMI
    bmi = calculate_bmi(weight, height)
    bmi_category = classify_bmi(bmi)

    # Calculate BMR and TDEE
    bmr = calculate_bmr(weight, height, age, gender)
    tdee = bmr * activity_factors[level]
    target_calories = adjust_calories_for_goal(tdee, goal)

    # Calculate Macros
    macros = split_macros(target_calories, goal)
    
    
    # Display Results
    st.markdown("---")
    st.subheader("📊 Your Health Report")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("BMI", round(bmi, 2), bmi_category)
    with col2:
        st.metric("BMR (kcal/day)", round(bmr, 0))
    with col3:
        st.metric("Target Calories", round(target_calories, 0))

    st.markdown("---")
    st.subheader("🥗 Daily Macros (grams)")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Protein", f"{macros['protein']}g")
    with col2:
        st.metric("Carbs", f"{macros['carbs']}g")
    with col3:
        st.metric("Fat", f"{macros['fat']}g")

    # Summary Table
    st.markdown("---")
    st.subheader("📋 Summary")
    summary_data = {
        "Metric": ["BMI", "BMI Category", "BMR", "TDEE", "Target Calories", "Protein", "Carbs", "Fat"],
        "Value": [
            f"{bmi}",
            bmi_category,
            f"{round(bmr, 2)} kcal",
            f"{round(tdee, 2)} kcal",
            f"{round(target_calories, 2)} kcal",
            f"{macros['protein']}g",
            f"{macros['carbs']}g",
            f"{macros['fat']}g"
        ]
    }
    st.table(summary_data)
