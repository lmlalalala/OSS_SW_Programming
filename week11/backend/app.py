from flask import Flask, jsonify, request
from feature_flags import get_feature_flags
from ab_test import assign_variant, EXPERIMENT_ID
from event_tracker import track_event

app = Flask(__name__)

USERS = {
    "user01": "user",
    "user02": "user",
    "admin01": "admin",
}


@app.route("/")
def home():
    return jsonify(message="Week 11 Feature Flags")


@app.route("/health")
def health():
    if request.args.get("simulate_failure") == "true":
        return jsonify(status="unhealthy"), 503

    return jsonify(status="healthy"), 200


@app.route("/api/features")
def features():
    user_id = request.args.get("user_id", "user01")

    if user_id not in USERS:
        return jsonify(error="Unknown user"), 404

    role = USERS[user_id]

    return jsonify(
        user_id=user_id,
        role=role,
        features=get_feature_flags(user_id, role)
    )


@app.route("/api/experiment")
def experiment():
    user_id = request.args.get("user_id", "user01")

    if user_id not in USERS:
        return jsonify(error="Unknown user"), 404

    return jsonify(
        experiment_id=EXPERIMENT_ID,
        user_id=user_id,
        variant=assign_variant(user_id)
    )


@app.route("/api/events", methods=["POST"])
def events():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    event = data.get("event")

    if user_id not in USERS:
        return jsonify(error="Unknown user"), 400

    if event not in ("impression", "click"):
        return jsonify(error="Invalid event"), 400

    record = track_event(user_id, event)

    return jsonify(record), 201


@app.route("/demo")
def demo():
    from flask import send_from_directory
    from pathlib import Path

    frontend = Path(__file__).resolve().parent.parent / "frontend"

    return send_from_directory(frontend, "index.html")


@app.route("/api/rollout")
def rollout_results():
    import json
    from pathlib import Path

    log_file = (
        Path(__file__).resolve().parent.parent
        / "logs"
        / "rollout-results.json"
    )

    if not log_file.exists():
        return jsonify(error="Rollout log not found"), 404

    return jsonify(
        json.loads(log_file.read_text(encoding="utf-8"))
    )
