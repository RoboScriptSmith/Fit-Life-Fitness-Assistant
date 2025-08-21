"""Simulated IoT wearable telemetry publisher for Fit-Life-Fitness-Assistant."""

import argparse
import os
import random
import time
import requests


def publish_once(url: str, username: str) -> dict:
    payload = {
        "username": username,
        "heart_rate": random.randint(65, 135),
        "steps": random.randint(800, 3200),
        "calories": random.randint(90, 340),
    }
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="Fit-Life IoT Telemetry Simulator")
    parser.add_argument("--url", default=os.getenv("UPLOAD_URL", "http://127.0.0.1:5000/upload"))
    parser.add_argument("--username", default=os.getenv("FITLIFE_USER", "admin"))
    parser.add_argument("--interval", type=float, default=10.0)
    parser.add_argument("--once", action="store_true", help="Send a single telemetry packet and exit")
    args = parser.parse_args()

    while True:
        res = publish_once(args.url, args.username)
        print("Telemetry uploaded:", res)
        if args.once:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
