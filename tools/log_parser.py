import json
from collections import Counter

from config import LOG_DIR

MAX_LINES = 200


def _read_log_file(log_type: str = "app"):
    filename = "app.log" if log_type == "app" else "access.log"
    path = LOG_DIR / filename
    entries = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries


def _filter_by_date(entries: list, date: str) -> list:
    return [e for e in entries if e["timestamp"].startswith(date)]


def load_app_logs(date: str) -> str:
    entries = _filter_by_date(_read_log_file("app"), date)
    if not entries:
        return f"No app logs found for {date}."

    level_counts = Counter(e["level"] for e in entries)
    service_counts = Counter(e["service"] for e in entries)

    lines = [f"## App Logs for {date}", f"Total entries: {len(entries)}", ""]
    lines.append("### Level Distribution")
    for level in ["FATAL", "ERROR", "WARN", "INFO", "DEBUG"]:
        if level in level_counts:
            lines.append(f"- {level}: {level_counts[level]}")

    lines.append("\n### Service Distribution")
    for svc, count in service_counts.most_common():
        lines.append(f"- {svc}: {count}")

    sample = entries[:MAX_LINES]
    lines.append(f"\n### Sample Entries (first {len(sample)} of {len(entries)})")
    for e in sample:
        lines.append(json.dumps(e))

    return "\n".join(lines)


def load_access_logs(date: str) -> str:
    entries = _filter_by_date(_read_log_file("access"), date)
    if not entries:
        return f"No access logs found for {date}."

    status_counts = Counter(e["status"] for e in entries)

    lines = [f"## Access Logs for {date}", f"Total requests: {len(entries)}", ""]
    lines.append("### Status Code Summary")
    for status in sorted(status_counts.keys()):
        lines.append(f"- {status}: {status_counts[status]}")

    sample = entries[:MAX_LINES]
    lines.append(f"\n### Sample Entries (first {len(sample)} of {len(entries)})")
    for e in sample:
        lines.append(json.dumps(e))

    return "\n".join(lines)


def load_logs_for_date_range(start_date: str, end_date: str, log_type: str = "app") -> str:
    from datetime import datetime, timedelta

    entries = _read_log_file(log_type)
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    lines = [f"## {log_type.capitalize()} Logs: {start_date} to {end_date}", ""]
    lines.append("### Per-Day Summary")

    current = start
    total = 0
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        day_entries = _filter_by_date(entries, date_str)
        count = len(day_entries)
        total += count

        if log_type == "app":
            level_counts = Counter(e["level"] for e in day_entries)
            lines.append(
                f"- {date_str}: {count} entries "
                f"(ERROR={level_counts.get('ERROR', 0)}, "
                f"WARN={level_counts.get('WARN', 0)}, "
                f"INFO={level_counts.get('INFO', 0)})"
            )
        else:
            error_count = sum(1 for e in day_entries if e["status"] >= 400)
            lines.append(f"- {date_str}: {count} requests (errors={error_count})")

        current += timedelta(days=1)

    lines.append(f"\nTotal: {total} entries across the period")
    return "\n".join(lines)
