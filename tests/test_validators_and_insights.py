import unittest

from src.fit_life.insights import build_recommendations, classify_heart_rate_zone
from src.fit_life.validators import validate_telemetry


class TestValidatorsAndInsights(unittest.TestCase):
    def test_telemetry_validation_and_zones(self):
        clean = validate_telemetry({"username": "aditya", "heart_rate": 115, "steps": 6000, "calories": 380})
        self.assertEqual(clean["heart_rate"], 115)
        with self.assertRaises(ValueError):
            validate_telemetry({"username": "aditya", "heart_rate": 320, "steps": 100, "calories": 50})

        self.assertEqual(classify_heart_rate_zone(72), "resting_recovery")
        self.assertEqual(classify_heart_rate_zone(112), "fat_burn")
        self.assertEqual(classify_heart_rate_zone(140), "cardio_endurance")
        self.assertEqual(classify_heart_rate_zone(172), "peak_effort")

        rec = build_recommendations({"readings": 1, "avg_heart_rate": 118, "total_steps": 9000, "total_calories": 600})
        self.assertEqual(rec["step_goal_progress_pct"], 100.0)


    def test_short_username_rejected(self):
        with self.assertRaises(ValueError):
            validate_telemetry({"username": "ab", "heart_rate": 80, "steps": 100, "calories": 20})


if __name__ == "__main__":
    unittest.main()
