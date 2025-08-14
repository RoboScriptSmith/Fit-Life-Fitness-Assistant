"""Heart-rate training zone and adaptive fitness recommendation engine."""

from typing import Dict, List


def classify_heart_rate_zone(heart_rate: float) -> str:
    if heart_rate <= 0:
        return "no_data"
    if heart_rate < 95:
        return "resting_recovery"
    if heart_rate < 125:
        return "fat_burn"
    if heart_rate < 155:
        return "cardio_endurance"
    return "peak_effort"


def build_recommendations(summary: Dict[str, object], step_goal: int = 8000, calorie_goal: int = 500) -> Dict[str, object]:
    avg_hr = float(summary.get("avg_heart_rate", 0))
    total_steps = int(summary.get("total_steps", 0))
    total_cal = int(summary.get("total_calories", 0))
    zone = classify_heart_rate_zone(avg_hr)

    tips: List[str] = []
    if int(summary.get("readings", 0)) == 0:
        tips.append("Sync your wearable sensor via /upload to start generating activity insights.")
    else:
        if total_steps < step_goal:
            remaining = step_goal - total_steps
            tips.append(f"Add ~{remaining} steps with a 15-20 minute brisk walk to hit your {step_goal} step target.")
        else:
            tips.append("Daily step goal achieved! Prioritize stretching and hydration.")

        if total_cal < calorie_goal:
            tips.append(f"Need ~{calorie_goal - total_cal} kcal more active burn to reach your session goal.")
        if zone == "peak_effort":
            tips.append("Average heart rate is in peak effort range — insert recovery intervals and monitor breathing.")
        elif zone == "resting_recovery":
            tips.append("Heart rate indicates recovery zone — suitable for mobility work or progressive cardio.")

    step_progress = min(100.0, round((total_steps / step_goal) * 100.0, 1)) if step_goal else 0.0
    return {
        "zone": zone,
        "step_goal_progress_pct": step_progress,
        "tips": tips,
    }
