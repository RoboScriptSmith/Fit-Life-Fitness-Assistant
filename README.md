# Fit-Life-Fitness-Assistant

An IoT biometric telemetry & personal fitness analytics dashboard built with Flask, SQLite, Chart.js, and adaptive heart-rate zone recommendations.

## Features

- **Hashed Authentication & SQLite Store (`src/fit_life/database.py`)**: Werkzeug PBKDF2 password hashing, telemetry logging, and aggregated user metrics.
- **Telemetry Ingestion & Validation (`src/fit_life/validators.py`)**: Validates IoT packets posted to `/upload` and `/api/v1/telemetry`.
- **Heart-Rate Zones & Coaching Tips (`src/fit_life/insights.py`)**: Classifies resting recovery, fat burn, cardio endurance, and peak effort zones with progress percentages.
- **Chart.js Web Dashboard (`templates/dashboard.html`)**: Interactive heart-rate and step-count visualizations.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Simulate wearable uploads in another terminal:

```bash
python iot_upload.py --once --username runner1
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

---
Release Version: `1.0.0`
