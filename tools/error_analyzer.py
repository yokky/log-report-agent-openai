from collections import Counter
from datetime import datetime, timedelta

from config import LOG_DIR
from tools.log_parser import _read_log_file, _filter_by_date


def analyze_error_frequency(date: str) -> str:
    entries = _filter_by_date(_read_log_file("app"), date)
    errors = [e for e in entries if e.get("level") in ("ERROR", "FATAL")]

    prev_date = (datetime.strptime(date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    prev_entries = _filter_by_date(_read_log_file("app"), prev_date)
    prev_errors = [e for e in prev_entries if e.get("level") in ("ERROR", "FATAL")]

    lines = [f"## Error Frequency Analysis for {date}", ""]
    lines.append(f"Total errors today: {len(errors)}")
    lines.append(f"Total errors yesterday ({prev_date}): {len(prev_errors)}")

    if prev_errors:
        change = ((len(errors) - len(prev_errors)) / len(prev_errors)) * 100
        lines.append(f"Day-over-day change: {change:+.1f}%")
    lines.append("")

    service_errors = Counter(e["service"] for e in errors)
    lines.append("### Errors by Service")
    for svc, count in service_errors.most_common():
        lines.append(f"- {svc}: {count}")

    error_types = Counter(e.get("error", "Unknown") for e in errors)
    lines.append("\n### Errors by Type (Top 5)")
    for err_type, count in error_types.most_common(5):
        lines.append(f"- {err_type}: {count}")

    lines.append("\n### Hourly Error Distribution")
    hourly = Counter()
    for e in errors:
        hour = e["timestamp"][11:13]
        hourly[hour] += 1
    for hour in sorted(hourly.keys()):
        lines.append(f"- {hour}:00: {hourly[hour]}")

    spike_hours = [h for h, c in hourly.items() if c > len(errors) / 24 * 2]
    if spike_hours:
        lines.append(f"\n[ALERT] Error spike detected at hours: {', '.join(sorted(spike_hours))}")

    return "\n".join(lines)


def get_error_details(date: str, error_type: str, limit: int = 10) -> str:
    entries = _filter_by_date(_read_log_file("app"), date)
    matching = [e for e in entries if e.get("error") == error_type]

    lines = [f"## Error Details: {error_type} on {date}", ""]
    lines.append(f"Total occurrences: {len(matching)}")
    lines.append(f"Showing first {min(limit, len(matching))} entries:")
    lines.append("")

    for e in matching[:limit]:
        lines.append(f"- [{e['timestamp']}] service={e['service']} trace_id={e.get('trace_id', 'N/A')}")
        lines.append(f"  message: {e['message']}")

    if len(matching) > limit:
        lines.append(f"\n... and {len(matching) - limit} more occurrences")

    services = set(e["service"] for e in matching)
    lines.append(f"\nAffected services: {', '.join(services)}")

    first_ts = matching[0]["timestamp"] if matching else "N/A"
    last_ts = matching[-1]["timestamp"] if matching else "N/A"
    lines.append(f"Time range: {first_ts} to {last_ts}")

    return "\n".join(lines)
