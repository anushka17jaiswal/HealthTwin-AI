
from datetime import datetime, timedelta
from chatbot import generate_health_recommendation


def calculate_bmi(weight, height):
    if weight <= 0 or height <= 0:
        raise ValueError("Weight and height must be greater than zero")

    height_m = height / 100
    return round(weight / (height_m * height_m), 1)


def bmi_status(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Healthy"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def calculate_bmr(weight, height, age, gender):
    if weight <= 0 or height <= 0 or age <= 0:
        raise ValueError("Invalid weight, height or age")

    gender = gender.lower()

    if gender == "male":
        return round((10 * weight) + (6.25 * height) - (5 * age) + 5)

    return round((10 * weight) + (6.25 * height) - (5 * age) - 161)


def calculate_tdee(bmr):
    return round(bmr * 1.4)


def calculate_water(weight):
    return round(weight * 0.035, 1)


def calculate_protein(weight):
    return round(weight * 1.2, 1)


def calculate_health_score(bmi, sleep, water):

    score = 100
    recommendations = []

    if sleep < 7:
        score -= 10
        recommendations.append(
            "😴 Try maintaining 7-9 hours of sleep every night."
        )

    if water < 2:
        score -= 10
        recommendations.append(
            "💧 Consider increasing your daily water intake."
        )

    if bmi < 18.5:
        score -= 10
        recommendations.append(
            "🥗 Focus on balanced meals and adequate nutrition."
        )

    elif bmi >= 25:
        score -= 10
        recommendations.append(
            "🏃 Include regular physical activity in your routine."
        )

    return max(0, score), recommendations


def predict_period(last_period, cycle_length):

    if not last_period:
        return "Not Applicable"

    try:
        cycle_length = int(cycle_length)

        if cycle_length < 1 or cycle_length > 90:
            return "Invalid Cycle Length"

        last_date = datetime.strptime(
            last_period, "%Y-%m-%d"
        )

        next_date = last_date + timedelta(days=cycle_length)

        return next_date.strftime("%d %b %Y")

    except (ValueError, TypeError):
        return "Invalid Date"


def analyze_health(data):

    weight = data.weight
    height = data.height
    age = data.age
    gender = data.gender.lower()
    sleep = data.sleep
    water = data.water

    if weight <= 0 or height <= 0 or age <= 0:
        raise ValueError("Please enter valid health details")

    if sleep < 0 or water < 0:
        raise ValueError("Sleep and water cannot be negative")

    bmi = calculate_bmi(weight, height)

    status = bmi_status(bmi)

    bmr = calculate_bmr(
        weight,
        height,
        age,
        gender
    )

    tdee = calculate_tdee(bmr)

    protein = calculate_protein(weight)

    water_goal = calculate_water(weight)

    score, recommendations = calculate_health_score(
        bmi,
        sleep,
        water
    )

    if gender == "female" and data.lastPeriod:
        next_period = predict_period(
            data.lastPeriod,
            data.cycleLength
        )
    else:
        next_period = "Not Applicable"

    # AI recommendation with fallback

    try:
        ai_recommendation = generate_health_recommendation(
            bmi=bmi,
            health_score=score,
            calories=tdee,
            protein=protein,
            water_goal=water_goal,
            sleep=sleep,
            next_period=next_period
        )

    except Exception as e:
        print("AI Recommendation Error:", str(e))

        ai_recommendation = (
            "Your health analysis is ready. "
            "Maintain a balanced diet, stay hydrated "
            "and follow a consistent sleep schedule."
        )

    return {
        "health_score": score,
        "bmi": bmi,
        "bmi_status": status,
        "bmr": bmr,
        "daily_calories": tdee,
        "protein_goal": protein,
        "water_goal": water_goal,
        "sleep": sleep,
        "water": water,
        "next_period": next_period,
        "ai_recommendation": ai_recommendation,
        "recommendations": recommendations
    }
