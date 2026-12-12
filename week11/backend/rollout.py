import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import urlopen
from urllib.error import URLError

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_FILE = BASE_DIR / "config" / "rollout.json"
LOG_FILE = BASE_DIR / "logs" / "rollout-results.json"

CONFIG = json.loads(
    CONFIG_FILE.read_text(encoding="utf-8")
)


def assign_version(user_id, percentage):
    key = f"canary:{user_id}"
    hash_value = hashlib.sha256(key.encode()).hexdigest()
    bucket = int(hash_value, 16) % 100

    if bucket < percentage:
        return CONFIG["canary_version"]

    return CONFIG["stable_version"]


def count_canary_users(percentage):
    return sum(
        assign_version(f"user{i}", percentage)
        == CONFIG["canary_version"]
        for i in range(10000)
    )


def health_check(percentage, fail_at=None):
    url = CONFIG["health_check"]["url"]

    if percentage == fail_at:
        url += "?simulate_failure=true"

    try:
        with urlopen(url, timeout=5) as response:
            data = json.loads(response.read())
            return (
                response.status == 200
                and data.get("status") == "healthy"
            )
    except (URLError, TimeoutError):
        return False


def simulate_rollout(fail_at=None):
    results = []
    active_percentage = 0

    for percentage in CONFIG["stages"]:
        previous_percentage = active_percentage
        active_percentage = percentage

        canary_users = count_canary_users(active_percentage)

        healthy = (
            not CONFIG["health_check"]["enabled"]
            or health_check(percentage, fail_at)
        )

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "percentage": percentage,
            "canary_users": canary_users,
            "stable_users": 10000 - canary_users,
            "health": "healthy" if healthy else "unhealthy",
            "action": "continue" if healthy else "stop"
        }

        if not healthy:
            if CONFIG["health_check"]["rollback_on_failure"]:
                active_percentage = previous_percentage

                record["action"] = "rollback"
                record["rollback_to"] = active_percentage
                record["restored_canary_users"] = (
                    count_canary_users(active_percentage)
                )

            results.append(record)
            break

        results.append(record)

    return {
        "stages": results,
        "final_percentage": active_percentage,
        "final_canary_users": count_canary_users(active_percentage)
    }


if __name__ == "__main__":
    report = {
        "total_simulated_users": 10000,
        "normal_rollout": simulate_rollout(),
        "failure_rollout": simulate_rollout(fail_at=50)
    }

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    LOG_FILE.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=2))
