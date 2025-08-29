from pathlib import Path
import tempfile
import unittest

from src.fit_life.config import AppConfig
from src.fit_life.database import FitnessRepository
from app import create_app


class TestFitLifeApp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db_path = str(Path(self.tmp.name) / "app.db")
        self.repo = FitnessRepository(db_path)
        self.app = create_app(config=AppConfig(database_path=db_path), repo=self.repo)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_register_upload_and_summary_endpoints(self):
        h = self.client.get("/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.get_json()["version"], "1.0.0")
        reg = self.client.post("/register", data={"username": "runner1", "password": "pass123"}, follow_redirects=False)
        self.assertEqual(reg.status_code, 302)

        bad_up = self.client.post("/upload", json={"username": "runner1", "heart_rate": 999, "steps": 100, "calories": 10})
        self.assertEqual(bad_up.status_code, 400)

        ok_up = self.client.post("/upload", json={"username": "runner1", "heart_rate": 118, "steps": 5200, "calories": 310})
        self.assertEqual(ok_up.status_code, 201)

        summ = self.client.get("/api/v1/summary/runner1")
        self.assertEqual(summ.status_code, 200)
        payload = summ.get_json()
        self.assertEqual(payload["summary"]["total_steps"], 5200)
        self.assertIn("zone", payload["recommendations"])

        dash = self.client.get("/dashboard")
        self.assertEqual(dash.status_code, 200)
        self.assertIn(b"runner1", dash.data)


if __name__ == "__main__":
    unittest.main()
