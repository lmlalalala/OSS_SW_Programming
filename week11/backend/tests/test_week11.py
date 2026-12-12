import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from app import app
from feature_flags import get_feature_flags
from ab_test import assign_variant
from rollout import assign_version, simulate_rollout


class Week11Tests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    @patch.dict("os.environ", {
        "NEW_UI": "true",
        "BETA_FEATURE": "true",
        "ADMIN_DASHBOARD": "true",
        "BETA_USERS": "user02"
    })
    def test_general_user(self):
        flags = get_feature_flags("user01", "user")
        self.assertTrue(flags["NEW_UI"])
        self.assertFalse(flags["BETA_FEATURE"])
        self.assertFalse(flags["ADMIN_DASHBOARD"])

    @patch.dict("os.environ", {
        "BETA_FEATURE": "true",
        "BETA_USERS": "user02"
    })
    def test_beta_user(self):
        flags = get_feature_flags("user02", "user")
        self.assertTrue(flags["BETA_FEATURE"])

    @patch.dict("os.environ", {
        "ADMIN_DASHBOARD": "true"
    })
    def test_admin_user(self):
        flags = get_feature_flags("admin01", "admin")
        self.assertTrue(flags["ADMIN_DASHBOARD"])

    @patch.dict("os.environ", {
        "NEW_UI": "false",
        "BETA_FEATURE": "false",
        "ADMIN_DASHBOARD": "false"
    })
    def test_disabled_flags(self):
        flags = get_feature_flags("admin01", "admin")
        self.assertFalse(any(flags.values()))

    def test_variant_consistency(self):
        first = assign_variant("user01")

        for _ in range(100):
            self.assertEqual(assign_variant("user01"), first)

    def test_variant_distribution(self):
        count_a = sum(
            assign_variant(f"user{i}") == "A"
            for i in range(10000)
        )

        self.assertTrue(4500 <= count_a <= 5500)

    def test_event_tracking(self):
        with tempfile.TemporaryDirectory() as directory:
            log_file = Path(directory) / "events.json"

            with patch("event_tracker.LOG_FILE", log_file):
                response = self.client.post(
                    "/api/events",
                    json={
                        "user_id": "user01",
                        "event": "click"
                    }
                )

                self.assertEqual(response.status_code, 201)

                events = json.loads(
                    log_file.read_text(encoding="utf-8")
                )

                self.assertEqual(len(events), 1)
                self.assertEqual(events[0]["variant"], "A")
                self.assertEqual(events[0]["event"], "click")

    def test_invalid_event(self):
        response = self.client.post(
            "/api/events",
            json={
                "user_id": "user01",
                "event": "invalid"
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_health_check(self):
        self.assertEqual(
            self.client.get("/health").status_code, 200
        )

        self.assertEqual(
            self.client.get(
                "/health?simulate_failure=true"
            ).status_code, 503
        )

    def test_canary_assignment(self):
        self.assertEqual(
            assign_version("user01", 0), "v1.0.0"
        )

        self.assertEqual(
            assign_version("user01", 100), "v1.1.0"
        )

    @patch("rollout.health_check", return_value=True)
    def test_normal_rollout(self, mock_health):
        result = simulate_rollout()

        self.assertEqual(result["final_percentage"], 100)
        self.assertEqual(result["final_canary_users"], 10000)

    @patch("rollout.health_check")
    def test_automatic_rollback(self, mock_health):
        mock_health.side_effect = [True, True, False]

        result = simulate_rollout(fail_at=50)

        self.assertEqual(result["final_percentage"], 10)
        self.assertEqual(result["final_canary_users"], 970)
        self.assertEqual(
            result["stages"][-1]["action"], "rollback"
        )

        self.assertEqual(len(result["stages"]), 3)


if __name__ == "__main__":
    unittest.main()
