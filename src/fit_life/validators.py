"""Telemetry and user registration payload validation."""


def validate_username(username: str) -> str:
    clean = (username or "").strip()
    if len(clean) < 3 or len(clean) > 40 or not clean.replace("_", "").isalnum():
        raise ValueError("Username must be 3-40 alphanumeric or underscore characters.")
    return clean


def validate_telemetry(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Telemetry payload must be a JSON object.")
    username = validate_username(str(payload.get("username", "")))
    try:
        heart_rate = int(payload["heart_rate"])
        steps = int(payload["steps"])
        calories = int(payload["calories"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("heart_rate, steps, and calories must be integers.") from exc

    if not (35 <= heart_rate <= 230):
        raise ValueError("heart_rate must be between 30 and 230 bpm.")
    if not (0 <= steps <= 150000):
        raise ValueError("steps must be between 0 and 150000.")
    if not (0 <= calories <= 15000):
        raise ValueError("calories must be between 0 and 15000.")

    return {
        "username": username,
        "heart_rate": heart_rate,
        "steps": steps,
        "calories": calories,
    }
