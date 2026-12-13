from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path

from ab_test import USER_IDS, assign_variant, EXPERIMENT_ID
from feature_flags import get_feature_flags
from event_tracker import track_event

app = Flask(__name__)

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"


@app.route("/")
@app.route("/demo")
def demo():
    return send_from_directory(FRONTEND, "index.html")


@app.route("/health")
def health():
    return jsonify(status="healthy"), 200


@app.route("/api/experiment")
def experiment():
    user_id = request.args.get("user_id", "U01")

    if user_id not in USER_IDS:
        return jsonify(error="Unknown user"), 404

    return jsonify(
        experiment_id=EXPERIMENT_ID,
        user_id=user_id,
        variant=assign_variant(user_id),
        features=get_feature_flags(user_id)
    )


@app.route("/api/events", methods=["POST"])
def events():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    event = data.get("event")
    session_id = data.get("session_id")

    if user_id not in USER_IDS:
        return jsonify(error="Unknown user"), 400

    if event not in (
        "impression", "click", "task_success", "task_error"
    ):
        return jsonify(error="Invalid event"), 400

    if not isinstance(session_id, str) or not session_id.strip():
        return jsonify(error="Missing session ID"), 400

    record = track_event(user_id, event, session_id)

    return jsonify(record), 201


if __name__ == "__main__":
    app.run(port=5013)
