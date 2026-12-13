import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)


def percentage(numerator, denominator):
    if denominator == 0:
        return None

    return round(numerator / denominator * 100, 2)


def calculate_metrics(events, variant, week=None):

    filtered = [
        row for row in events
        if row["variant"] == variant
        and row["source"] == "synthetic_14day"
        and (week is None or row["week"] == str(week))
    ]

    impressions = {
        row["session_id"] for row in filtered
        if row["event"] == "impression"
    }

    clicks = {
        row["session_id"] for row in filtered
        if row["event"] == "click"
    } & impressions

    successes = {
        row["session_id"] for row in filtered
        if row["event"] == "task_success"
    } & clicks

    errors = {
        row["session_id"] for row in filtered
        if row["event"] == "task_error"
    } & clicks

    return {
        "impressions": len(impressions),
        "clicks": len(clicks),
        "successes": len(successes),
        "errors": len(errors),
        "ctr": percentage(len(clicks), len(impressions)),
        "task_success_rate": percentage(
            len(successes), len(clicks)
        ),
        "error_rate": percentage(
            len(errors), len(clicks)
        )
    }


def calculate_feedback(feedback, variant):

    users = [
        row for row in feedback
        if row["variant"] == variant
    ]

    count = len(users)

    if count == 0:
        raise ValueError("Missing persona group")

    return {
        "users": count,
        "click_intent_rate": percentage(
            sum(row["click_intent"] for row in users),
            count
        ),
        "satisfaction": round(
            sum(row["satisfaction"] for row in users) / count, 2
        ),
        "clarity": round(
            sum(row["clarity"] for row in users) / count, 2
        ),
        "usability": round(
            sum(row["usability"] for row in users) / count, 2
        )
    }


def difference(a, b):
    if a is None or b is None:
        return None

    return round(b - a, 2)


def display(value, suffix=""):
    if value is None:
        return "N/A"

    return f"{value}{suffix}"


def write_report(filename, title, metrics):

    a = metrics["A"]
    b = metrics["B"]

    lines = [
        f"# {title}",
        "",
        "> Source: synthetic_14day",
        "> Synthetic data, not actual two-week operation.",
        "",
        "| Metric | A | B | B - A |",
        "|---|---:|---:|---:|"
    ]

    fields = [
        ("Impressions", "impressions", ""),
        ("Clicks", "clicks", ""),
        ("Successes", "successes", ""),
        ("Errors", "errors", ""),
        ("CTR", "ctr", "%"),
        ("Task Success Rate", "task_success_rate", "%"),
        ("Error Rate", "error_rate", "%")
    ]

    for label, key, suffix in fields:

        diff = difference(a[key], b[key])
        diff_suffix = "%p" if suffix == "%" else ""

        lines.append(
            f"| {label} | "
            f"{display(a[key], suffix)} | "
            f"{display(b[key], suffix)} | "
            f"{display(diff, diff_suffix)} |"
        )

    lines.extend([
        "",
        "Both groups use the same behavior probabilities.",
        "Observed differences may result from random variation.",
        ""
    ])

    (REPORTS / filename).write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


with (DATA / "simulated_events.csv").open(
    encoding="utf-8", newline=""
) as file:

    events = list(csv.DictReader(file))


feedback = json.loads(
    (ROOT / "experiments" / "user_feedback.json")
    .read_text(encoding="utf-8")
)


results = {
    "simulation_source": "synthetic_14day",
    "feedback_source": "llm_persona_simulation",
    "overall": {},
    "week1": {},
    "week2": {},
    "weekly_change": {},
    "llm_feedback": {}
}


for variant in ("A", "B"):

    results["overall"][variant] = calculate_metrics(
        events, variant
    )

    results["week1"][variant] = calculate_metrics(
        events, variant, 1
    )

    results["week2"][variant] = calculate_metrics(
        events, variant, 2
    )

    results["llm_feedback"][variant] = calculate_feedback(
        feedback, variant
    )

    results["weekly_change"][variant] = {
        key: difference(
            results["week1"][variant][key],
            results["week2"][variant][key]
        )
        for key in (
            "ctr", "task_success_rate", "error_rate"
        )
    }


(DATA / "metrics_summary.json").write_text(
    json.dumps(results, indent=2, ensure_ascii=False),
    encoding="utf-8"
)


write_report(
    "WEEK1_METRICS.md",
    "Week 1 Simulation Metrics",
    results["week1"]
)

write_report(
    "WEEK2_METRICS.md",
    "Week 2 Simulation Metrics",
    results["week2"]
)

write_report(
    "OVERALL_METRICS.md",
    "Overall 14-Day Simulation Metrics",
    results["overall"]
)


print(json.dumps(results, indent=2, ensure_ascii=False))

print("\nMetrics analysis completed.")
print("JSON summary and three Markdown reports generated.")
