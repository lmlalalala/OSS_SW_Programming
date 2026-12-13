import csv
import json
import sys
import unittest
from pathlib import Path
from collections import Counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "backend"))

from ab_test import USER_IDS, ASSIGNMENTS, assign_variant
from feature_flags import get_feature_flags
from app import app


class ExperimentTests(unittest.TestCase):

    def test_user_count(self):
        self.assertEqual(len(USER_IDS), 10)

    def test_balanced_assignment(self):
        counts = Counter(ASSIGNMENTS.values())
        self.assertEqual(counts["A"], 5)
        self.assertEqual(counts["B"], 5)

    def test_assignment_consistency(self):
        for user_id in USER_IDS:
            self.assertEqual(
                assign_variant(user_id),
                ASSIGNMENTS[user_id]
            )

    @patch.dict("os.environ", {"IMPROVED_CTA": "true"})
    def test_feature_flag_enabled(self):
        for user_id in USER_IDS:
            expected = assign_variant(user_id) == "B"

            self.assertEqual(
                get_feature_flags(user_id)["IMPROVED_CTA"],
                expected
            )

    @patch.dict("os.environ", {"IMPROVED_CTA": "false"})
    def test_feature_flag_disabled(self):
        for user_id in USER_IDS:
            self.assertFalse(
                get_feature_flags(user_id)["IMPROVED_CTA"]
            )

    def test_health_endpoint(self):
        with app.test_client() as client:
            response = client.get("/health")
            self.assertEqual(response.status_code, 200)

    def test_experiment_endpoint(self):
        with app.test_client() as client:
            response = client.get(
                "/api/experiment?user_id=U01"
            )

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json["variant"], "A")

    def test_invalid_user(self):
        with app.test_client() as client:
            response = client.get(
                "/api/experiment?user_id=INVALID"
            )

            self.assertEqual(response.status_code, 404)

    def test_invalid_event(self):
        with app.test_client() as client:
            response = client.post(
                "/api/events",
                json={
                    "user_id": "U01",
                    "session_id": "test-session",
                    "event": "invalid"
                }
            )

            self.assertEqual(response.status_code, 400)

    def test_missing_session(self):
        with app.test_client() as client:
            response = client.post(
                "/api/events",
                json={
                    "user_id": "U01",
                    "event": "click"
                }
            )

            self.assertEqual(response.status_code, 400)

    def test_llm_feedback(self):
        feedback = json.loads(
            (ROOT / "experiments" / "user_feedback.json")
            .read_text(encoding="utf-8")
        )

        self.assertEqual(len(feedback), 10)

        self.assertEqual(
            {row["user_id"] for row in feedback},
            set(USER_IDS)
        )

        for row in feedback:
            self.assertEqual(
                row["variant"],
                assign_variant(row["user_id"])
            )

            self.assertIsInstance(row["click_intent"], bool)

            for key in ("satisfaction", "clarity", "usability"):
                self.assertIn(row[key], range(1, 6))

    def test_simulation_data(self):
        with (ROOT / "data" / "simulated_events.csv").open(
            encoding="utf-8", newline=""
        ) as file:
            events = list(csv.DictReader(file))

        impressions = [
            row for row in events
            if row["event"] == "impression"
        ]

        sessions = {
            row["session_id"] for row in impressions
        }

        self.assertEqual(len(impressions), 140)
        self.assertEqual(len(sessions), 140)

        counts = Counter(
            row["variant"] for row in impressions
        )

        self.assertEqual(counts["A"], 70)
        self.assertEqual(counts["B"], 70)

        for row in events:
            self.assertEqual(
                row["source"], "synthetic_14day"
            )

            self.assertEqual(
                row["variant"],
                assign_variant(row["user_id"])
            )

        self.assertEqual(
            {int(row["day"]) for row in events},
            set(range(1, 15))
        )


if __name__ == "__main__":
    unittest.main()
