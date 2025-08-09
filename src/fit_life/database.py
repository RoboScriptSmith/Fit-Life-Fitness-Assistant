"""SQLite repository with password hashing and telemetry persistence."""

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Dict, List, Optional
from werkzeug.security import check_password_hash, generate_password_hash


class FitnessRepository:
    def __init__(self, db_path: str = "./data/fitlife.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS fitness_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    heart_rate INTEGER NOT NULL,
                    steps INTEGER NOT NULL,
                    calories INTEGER NOT NULL,
                    timestamp TEXT NOT NULL
                )
                """
            )

    def create_user(self, username: str, password: str) -> bool:
        if len(password or "") < 4:
            raise ValueError("Password must be at least 4 characters.")
        pw_hash = generate_password_hash(password)
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    (username, pw_hash, now),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def verify_user(self, username: str, password: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if not row:
            return False
        return check_password_hash(row["password_hash"], password)

    def log_telemetry(
        self,
        username: str,
        heart_rate: int,
        steps: int,
        calories: int,
        timestamp: Optional[str] = None,
    ) -> None:
        ts = timestamp or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO fitness_data (username, heart_rate, steps, calories, timestamp) VALUES (?, ?, ?, ?, ?)",
                (username, heart_rate, steps, calories, ts),
            )

    def recent_entries(self, username: str, limit: int = 10) -> List[Dict]:
        safe_limit = max(1, min(100, int(limit)))
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, username, heart_rate, steps, calories, timestamp FROM fitness_data WHERE username = ? ORDER BY id DESC LIMIT ?",
                (username, safe_limit),
            ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def user_summary(self, username: str) -> Dict[str, object]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS readings,
                    COALESCE(AVG(heart_rate), 0) AS avg_hr,
                    COALESCE(MAX(heart_rate), 0) AS peak_hr,
                    COALESCE(SUM(steps), 0) AS total_steps,
                    COALESCE(SUM(calories), 0) AS total_calories
                FROM fitness_data
                WHERE username = ?
                """,
                (username,),
            ).fetchone()
        return {
            "username": username,
            "readings": int(row["readings"]),
            "avg_heart_rate": round(float(row["avg_hr"]), 1),
            "peak_heart_rate": int(row["peak_hr"]),
            "total_steps": int(row["total_steps"]),
            "total_calories": int(row["total_calories"]),
        }
