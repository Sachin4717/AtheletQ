"""Scoring, feedback, risk, training and diet rules ported from mockApiService.ts.

Deviations now come from real pose measurement (pose.py), not random numbers.
"""
from . import pose

MAX_SCORES = {"shoulder": 30, "elbow": 25, "hip": 25, "spine": 20}
SPORTS = ["Basketball", "Soccer", "Tennis", "Baseball", "Volleyball", "Swimming", "Running", "Cycling", "Cricket"]
REFERENCE = dict(zip(SPORTS, [1, 2, 3, 4, 5, 6, 7, 8, 1]))
# 60 degrees of difference scores zero; maps degrees onto the original 0-25 scale.
SCALE = 25 / 60


def feedback_for(d, degrees, sport):
    tips, errors = [], []

    def add(error, tip):
        errors.append(error)
        tips.append(tip)

    if d["shoulder"] > 15:
        add("Excessive shoulder rotation detected", f"Your shoulder angle differs from the reference by {degrees['shoulder']}°. Focus on keeping your shoulder stable and aligned with your torso.")
    elif d["shoulder"] > 10:
        add("Moderate shoulder misalignment", f"Your shoulder alignment needs improvement ({degrees['shoulder']}° from the reference). Practice controlled movements to build stability.")
    if d["elbow"] > 12:
        add("Improper elbow extension", f"Elbow extension is {degrees['elbow']}° off the reference. This reduces power transfer and may strain the elbow over time.")
    elif d["elbow"] < 4:
        tips.append("Excellent elbow extension! This gives you optimal power. Maintain this form.")
    if d["hip"] > 12:
        add("Hip rotation imbalance", f"Your hip angle differs by {degrees['hip']}°. Engage your core more actively to prevent lower back strain and improve stability.")
    if d["spine"] > 15:
        add("Spinal misalignment - high injury risk", f"Your torso lean differs by {degrees['spine']}°. Focus on maintaining a neutral spine position.")
    elif d["spine"] > 8:
        add("Minor spinal deviation", f"Your spine shows slight deviation ({degrees['spine']}°). Core strengthening exercises will help maintain proper alignment.")

    for name, joint, tip in [
        ("Basketball", "hip", "For basketball, improve your jump landing technique by keeping hips aligned to prevent knee injuries."),
        ("Tennis", "shoulder", "Tennis requires precise shoulder control. Work on your serve mechanics to prevent shoulder injuries."),
        ("Running", "spine", "Running form: maintain an upright posture to reduce impact stress on your spine."),
        ("Cricket", "shoulder", "Cricket batting/bowling: maintain stable shoulder rotation to prevent rotator cuff injuries and improve shot power."),
    ]:
        if sport == name and d[joint] > 10:
            tips.append(tip)

    average = sum(d.values()) / len(d)
    if all(v < 8 for v in d.values()):
        tips.append(f"🌟 Exceptional form for {sport}! Your movements closely match the reference.")
        tips.append("💪 Your kinetic chain is well-aligned. Keep up the outstanding work!")
    elif average < 12:
        tips.append("✅ Good overall form! Focus on the specific corrections above to reach elite level.")
    elif average < 18:
        tips.append("📈 You have solid potential! Work on the identified weaknesses to improve.")
    else:
        tips.append("💡 Don't be discouraged! Focus on correcting one movement at a time.")
        tips.append("🎯 Recommendation: Work with a coach on your specific areas of concern.")
    return tips[:5], errors


def injury_risk(ratio, errors, profile):
    risks = []
    for error, items in [
        ("Spinal misalignment - high injury risk", ["High risk of lumbar strain or herniated disc", "Potential for chronic lower back pain"]),
        ("Excessive shoulder rotation detected", ["Rotator cuff tear risk", "Shoulder impingement syndrome"]),
        ("Hip rotation imbalance", ["Lower back compensation injury", "Hip flexor strain"]),
        ("Improper elbow extension", ["Tennis elbow (lateral epicondylitis)", "Reduced joint longevity"]),
    ]:
        if error in errors:
            risks += items
    injuries = profile["previous_injuries"].strip()
    if injuries:
        risks.append(f"Re-injury risk in previously affected areas: {injuries[:50]}")
    if profile["age"] > 40:
        risks.append("Age-related recovery time may be extended")

    low, high = min(ratio.values()), max(ratio.values())
    if len(errors) >= 3 or ratio["spine"] < 0.5 or high - low > 0.5:
        return "High", f"Critical form issues detected. {len(errors)} movement errors identified that may increase injury risk. Correct these before continuing hard training.", risks[:4]
    if errors or ratio["spine"] < 0.65 or low < 0.6:
        return "Medium", f"{len(errors)} movement error(s) detected. Address these to prevent long-term injury. Focus on correcting identified weaknesses.", risks[:3]
    risks = risks or ["Excellent form minimizes injury risk", "Continue proper warm-up and cool-down routines"]
    return "Low", "Your form is well-balanced and stable. Continue with consistent training and proper warm-ups.", risks[:2]


def training_plan(profile, ratio):
    sport, level = profile["sport"], profile["experience"]
    intensity = {"beginner": "Low to Moderate", "intermediate": "Moderate to High", "advanced": "High Intensity"}[level]
    not_beginner, advanced = level != "beginner", level == "advanced"
    easy = {"beginner": "3-5 km", "intermediate": "6-8 km", "advanced": "8-12 km"}[level]
    plans = {
        "Basketball": [f"Monday: {intensity} Basketball Drills & Shooting Practice (60-90 min)", "Tuesday: Lower Body Strength Training - Squats, Lunges, Box Jumps", "Wednesday: Cardio & Agility - Ladder Drills, Cone Exercises", not_beginner and "Thursday: Full Court Scrimmage & Game Scenarios", "Friday: Core & Upper Body - Planks, Medicine Ball Throws", advanced and "Saturday: High-Intensity Interval Training (HIIT) & Plyometrics", "Sunday: Active Recovery - Light Stretching, Yoga"],
        "Soccer": [f"Monday: {intensity} Soccer Skills - Dribbling, Passing (60-90 min)", "Tuesday: Endurance Running - 5-8 km at moderate pace", "Wednesday: Lower Body & Core Strength", not_beginner and "Thursday: Match Play & Tactical Training", "Friday: Sprint Intervals & Agility Work", advanced and "Saturday: Position-Specific Drills & Conditioning", "Sunday: Rest or Light Recovery Run"],
        "Tennis": [f"Monday: {intensity} Tennis Technique - Serve, Groundstrokes", "Tuesday: Upper Body & Core Strength Training", "Wednesday: Footwork & Agility Drills", "Thursday: Match Play & Strategy", "Friday: Explosive Power - Medicine Ball, Resistance Bands", advanced and "Saturday: Advanced Tactics & Conditioning", "Sunday: Rest & Foam Rolling"],
        "Running": [f"Monday: Easy Run - {easy}", "Tuesday: Strength Training - Legs & Core", "Wednesday: Tempo Run or Intervals", "Thursday: Cross-Training - Cycling or Swimming", "Friday: Easy Recovery Run", "Saturday: Long Run - 15-20 km" if advanced else "Saturday: Moderate Distance Run", "Sunday: Rest or Active Stretching"],
        "Cricket": [f"Monday: {intensity} Batting Practice - Technique & Shot Selection", "Tuesday: Bowling Drills & Fielding Practice", "Wednesday: Strength Training - Legs, Core & Shoulders", not_beginner and "Thursday: Match Simulation - Batting & Bowling", "Friday: Agility & Quick Reflexes Training", advanced and "Saturday: Power Hitting & Spin Bowling Practice", "Sunday: Rest & Stretching - Focus on Shoulder & Wrist Recovery"],
    }
    generic = [f"Monday: {intensity} Sport-Specific Skills Training", "Tuesday: Strength & Conditioning", "Wednesday: Cardio & Endurance Work", "Thursday: Technical Practice", "Friday: Power & Explosiveness Training", advanced and "Saturday: Competition Simulation", "Sunday: Rest & Recovery"]
    schedule = [line for line in plans.get(sport, generic) if line]

    age = profile["age"]
    diet = [f"Prioritize lean protein (chicken, fish, tofu, eggs) - {'2.0g' if advanced else '1.6g'}/kg body weight for muscle repair and growth."]
    if profile["stamina"] == "low":
        diet.append("Focus on complex carbohydrates (oats, quinoa, sweet potato) to build energy reserves. Eat 4-5 small meals throughout the day.")
    else:
        diet.append(f"Complex carbohydrates (brown rice, whole grain pasta) for sustained energy - {'5-7g' if advanced else '4-5g'}/kg body weight.")
    diet.append(f"Stay hydrated: Drink at least {'3-3.5' if age > 40 else '3.5-4'} liters of water daily, more during training.")
    diet.append("Include healthy fats (avocado, nuts, olive oil, fatty fish) for joint health and hormone production.")
    if profile["weight"] / (profile["height"] / 100) ** 2 > 25:
        diet.append("Consider portion control and increase vegetable intake to support weight management while maintaining performance.")
    if sport in ("Basketball", "Volleyball"):
        diet.append("Calcium and Vitamin D rich foods (dairy, fortified alternatives) to support bone health for jumping sports.")
    if age > 35:
        diet.append("Include anti-inflammatory foods (berries, turmeric, ginger) to aid recovery and joint health.")
    weakest = min(ratio, key=ratio.get)
    if ratio[weakest] < 0.7:
        diet.append(f"Targeted nutrition for {weakest} recovery: collagen peptides and omega-3 supplements may help strengthen this area.")
    return {"schedule": schedule, "diet": diet}


def analyze_video(path, profile):
    angles, frames = pose.measure(path)
    sport = profile["sport"]
    real, reference = pose.compare(angles, REFERENCE[sport], closest=sport == "Cricket")
    d = {j: v * SCALE for j, v in real.items()}
    degrees = {j: round(v) for j, v in real.items()}
    scores = {j: {"score": max(0, round(top - d[j] / 25 * top)), "max": top} for j, top in MAX_SCORES.items()}
    ratio = {j: s["score"] / s["max"] for j, s in scores.items()}
    total = sum(s["score"] for s in scores.values())
    tips, errors = feedback_for(d, degrees, sport)
    level, details, risks = injury_risk(ratio, errors, profile)
    potential = total * max(0.7, 1 - abs(profile["age"] - 25) / 100) * 0.85
    potential *= {"beginner": 0.85, "intermediate": 1.0, "advanced": 1.1}[profile["experience"]]
    potential *= {"low": 0.9, "medium": 1.0, "high": 1.1}[profile["stamina"]]
    return {
        "total_score": total,
        "fitness_potential": min(100, round(potential)),
        "joint_scores": scores,
        "feedback": tips,
        "errors": errors,
        "risk_level": level,
        "risk_details": details,
        "risks": risks,
        "plan": training_plan(profile, ratio),
        "reference_number": reference,
        "pose_frames": frames,
    }
