import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from ab_test import assign_variant, EXPERIMENT_ID
from feature_flags import get_feature_flags

LOG_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "experiment_events.json"
)

LOG_LOCK = Lock()


def track_event(user_id, event, session_id):
    enabled = get_feature_flags(user_id)["IMPROVED_CTA"]

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "experiment_id": EXPERIMENT_ID,
        "user_id": user_id,
        "session_id": session_id,
        "variant": assign_variant(user_id),
        "feature_enabled": enabled,
        "event": event,
        "source": "local_demo"
    }

    with LOG_LOCK:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

        if LOG_FILE.exists():
            events = json.loads(
                LOG_FILE.read_text(encoding="utf-8")
            )
        else:
            events = []

        events.append(record)

        LOG_FILE.write_text(
            json.dumps(events, indent=2),
            encoding="utf-8"
        )

    return record
