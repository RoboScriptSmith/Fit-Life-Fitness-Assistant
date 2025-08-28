"""Flask web and REST API entrypoint for Fit-Life-Fitness-Assistant."""

from pathlib import Path
from typing import Optional
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from src.fit_life.config import AppConfig, get_config
from src.fit_life.database import FitnessRepository
from src.fit_life.insights import build_recommendations
from src.fit_life.validators import validate_telemetry, validate_username


ROOT_DIR = Path(__file__).resolve().parent


def create_app(config: Optional[AppConfig] = None, repo: Optional[FitnessRepository] = None) -> Flask:
    cfg = config or get_config()
    store = repo or FitnessRepository(cfg.database_path)

    app = Flask(
        __name__,
        template_folder=str(ROOT_DIR / "templates"),
        static_folder=str(ROOT_DIR / "static"),
    )
    app.secret_key = cfg.secret_key

    @app.route("/health", methods=["GET"])
    @app.route("/api/v1/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "service": "fit-life-fitness-assistant", "version": "1.0.0"})

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            try:
                username = validate_username(request.form.get("username", ""))
                password = request.form.get("password", "")
                created = store.create_user(username, password)
                if not created:
                    return render_template("index.html", error="Username already registered."), 409
                session["username"] = username
                return redirect(url_for("dashboard"))
            except ValueError as exc:
                return render_template("index.html", error=str(exc)), 400
        return render_template("index.html")

    @app.route("/", methods=["GET", "POST"])
    @app.route("/login", methods=["GET", "POST"])
    def index():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            password = request.form.get("password") or ""
            if store.verify_user(username, password):
                session["username"] = username
                return redirect(url_for("dashboard"))
            return render_template("index.html", error="Invalid username or password provided."), 401
        return render_template("index.html")

    @app.route("/logout", methods=["POST", "GET"])
    def logout():
        session.pop("username", None)
        return redirect(url_for("index"))

    @app.route("/dashboard")
    def dashboard():
        if "username" not in session:
            return redirect(url_for("index"))
        username = session["username"]
        entries = store.recent_entries(username, limit=15)
        chart_rows = [[e["id"], e["username"], e["heart_rate"], e["steps"], e["calories"], e["timestamp"]] for e in entries]
        summary = store.user_summary(username)
        recs = build_recommendations(summary, step_goal=cfg.daily_step_goal, calorie_goal=cfg.daily_calorie_goal)
        return render_template("dashboard.html", username=username, data=chart_rows, summary=summary, recommendations=recs)

    @app.route("/upload", methods=["POST"])
    @app.route("/api/v1/telemetry", methods=["POST"])
    def upload():
        try:
            clean = validate_telemetry(request.get_json(silent=True))
        except ValueError as exc:
            return jsonify({"status": "error", "detail": str(exc)}), 400
        store.log_telemetry(
            username=clean["username"],
            heart_rate=clean["heart_rate"],
            steps=clean["steps"],
            calories=clean["calories"],
        )
        return jsonify({"status": "success"}), 201

    @app.route("/api/v1/summary/<username>", methods=["GET"])
    def summary_endpoint(username: str):
        summary = store.user_summary(username)
        recs = build_recommendations(summary, step_goal=cfg.daily_step_goal, calorie_goal=cfg.daily_calorie_goal)
        return jsonify({"summary": summary, "recommendations": recs})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=get_config().port)
