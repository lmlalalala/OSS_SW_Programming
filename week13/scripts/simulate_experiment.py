import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "backend"))

from ab_test import USER_IDS, assign_variant, EXPERIMENT_ID

SEED = 20261213
DAYS = 14

CLICK_PROBABILITY = 0.5
SUCCESS_PROBABILITY = 0.9

rng = random.Random(SEED)

OUTPUT = ROOT / "data" / "simulated_events.csv"

records = []


def add_event(day, user_id, session_id, event):
    variant = assign_variant(user_id)

    records.append({
        "day": day,
        "week": 1 if day <= 7 else 2,
        "experiment_id": EXPERIMENT_ID,
        "user_id": user_id,
        "session_id": session_id,
        "variant": variant,
        "feature_enabled": variant == "B",
        "event": event,
        "source": "synthetic_14day"
    })


for day in range(1, DAYS + 1):

    for user_id in USER_IDS:

        session_id = f"SIM-D{day:02d}-{user_id}"

        add_event(day, user_id, session_id, "impression")

        if rng.random() < CLICK_PROBABILITY:

            add_event(day, user_id, session_id, "click")

            if rng.random() < SUCCESS_PROBABILITY:
                add_event(day, user_id, session_id, "task_success")
            else:
                add_event(day, user_id, session_id, "task_error")


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(records[0].keys())
    )

    writer.writeheader()
    writer.writerows(records)


print("14-day simulation completed")
print(f"Seed: {SEED}")
print(f"Users: {len(USER_IDS)}")
print(f"Sessions: {DAYS * len(USER_IDS)}")
print(f"Total events: {len(records)}")
print(f"Output: {OUTPUT}")
