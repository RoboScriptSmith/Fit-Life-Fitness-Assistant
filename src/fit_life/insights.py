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


