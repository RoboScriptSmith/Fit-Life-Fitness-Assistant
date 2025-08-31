from pathlib import Path
import tempfile
import unittest

from src.fit_life.database import FitnessRepository


class TestFitnessRepository(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = FitnessRepository(str(Path(self.tmp.name) / "test.db"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_user_auth_and_telemetry_summary(self):
        self.assertTrue(self.repo.create_user("aditya", "secret123"))
        self.assertFalse(self.repo.create_user("aditya", "secret123"))
        self.assertTrue(self.repo.verify_user("aditya", "secret123"))
        self.assertFalse(self.repo.verify_user("aditya", "wrong"))

        self.repo.log_telemetry("aditya", 110, 4500, 320, "2025-08-10 09:00:00")
        self.repo.log_telemetry("aditya", 120, 4200, 290, "2025-08-10 18:00:00")
        summary = self.repo.user_summary("aditya")
        self.assertEqual(summary["readings"], 2)
        self.assertEqual(summary["total_steps"], 8700)
        self.assertEqual(summary["avg_heart_rate"], 115.0)


    def test_empty_user_summary(self):
        empty = self.repo.user_summary("nobody")
        self.assertEqual(empty["readings"], 0)
        self.assertEqual(empty["total_steps"], 0)


if __name__ == "__main__":
    unittest.main()
