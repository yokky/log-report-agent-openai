from collections import Counter, defaultdict
from datetime import datetime, timedelta

from config import LOG_DIR
from tools.log_parser import _read_log_file, _filter_by_date


def analyze_traffic_volume(date: str) -> str:
    entries = _filter_by_date(_read_log_file("access"), date)
    if not entries:
        return f"No access logs found for {date}."

    lines = [f"## Traffic Volume Analysis for {date}", ""]
    lines.append(f"Total requests: {len(entries)}")

    ips = set(e["ip"] for e in entries)
    lines.append(f"Unique IPs: {len(ips)}")

    hourly = Counter()
    for e in entries:
        hour = e["timestamp"][11:13]
        hourly[hour] += 1

    lines.append("\n### Requests per Hour")
    peak_hour = None
    peak_count = 0
    for hour in sorted(hourly.keys()):
        count = hourly[hour]
        if count > peak_count:
            peak_count = count
            peak_hour = hour
        bar = "#" * (count // 20)
        lines.append(f"- {hour}:00: {count} {bar}")

    lines.append(f"\nPeak hour: {peak_hour}:00 ({peak_count} requests)")

    endpoints = Counter(f"{e['method']} {e['path']}" for e in entries)
    lines.append("\n### Top 10 Endpoints")
    for endpoint, count in endpoints.most_common(10):
        lines.append(f"- {endpoint}: {count}")

    methods = Counter(e["method"] for e in entries)
    lines.append("\n### HTTP Methods")
    for method, count in methods.most_common():
        lines.append(f"- {method}: {count}")

    return "\n".join(lines)


def compare_traffic_across_days(start_date: str, end_date: str) -> str:
    entries = _read_log_file("access")
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    lines = [f"## Traffic Comparison: {start_date} to {end_date}", ""]

    daily_counts = []
    current = start
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        day_entries = _filter_by_date(entries, date_str)
        daily_counts.append((date_str, len(day_entries)))
        current += timedelta(days=1)

    lines.append("### Daily Request Counts")
    prev_count = None
    for date_str, count in daily_counts:
        if prev_count is not None and prev_count > 0:
            change = ((count - prev_count) / prev_count) * 100
            lines.append(f"- {date_str}: {count} ({change:+.1f}% vs previous day)")
        else:
            lines.append(f"- {date_str}: {count}")
        prev_count = count

    counts_only = [c for _, c in daily_counts]
    busiest = max(daily_counts, key=lambda x: x[1])
    quietest = min(daily_counts, key=lambda x: x[1])

    lines.append(f"\nBusiest day: {busiest[0]} ({busiest[1]} requests)")
    lines.append(f"Quietest day: {quietest[0]} ({quietest[1]} requests)")
    lines.append(f"Average daily requests: {sum(counts_only) // len(counts_only)}")

    if len(counts_only) >= 3:
        first_half = sum(counts_only[: len(counts_only) // 2])
        second_half = sum(counts_only[len(counts_only) // 2 :])
        if second_half > first_half * 1.1:
            trend = "increasing"
        elif second_half < first_half * 0.9:
            trend = "decreasing"
        else:
            trend = "stable"
        lines.append(f"Weekly trend: {trend}")

    return "\n".join(lines)
