"""Environment configuration for Fit-Life-Fitness-Assistant."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    secret_key: str = "dev-local-session-key"
    database_path: str = "./data/fitlife.db"
    daily_step_goal: int = 8000  # WHO baseline
    daily_calorie_goal: int = 500
    port: int = 5000


def get_config() -> AppConfig:
    return AppConfig(
        secret_key=os.getenv("FLASK_SECRET_KEY", "dev-local-session-key"),
        database_path=os.getenv("DATABASE_PATH", "./data/fitlife.db"),
        daily_step_goal=max(1000, int(os.getenv("DAILY_STEP_GOAL", "8000"))),
        daily_calorie_goal=max(100, int(os.getenv("DAILY_CALORIE_GOAL", "500"))),
        port=int(os.getenv("PORT", "5000")),
    )
