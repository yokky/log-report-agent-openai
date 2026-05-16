import statistics
from collections import Counter, defaultdict

from config import LOG_DIR
from tools.log_parser import _read_log_file, _filter_by_date


def analyze_response_times(date: str) -> str:
    entries = _filter_by_date(_read_log_file("access"), date)
    if not entries:
        return f"No access logs found for {date}."

    times = [e["response_time_ms"] for e in entries]

    lines = [f"## Response Time Analysis for {date}", ""]
    lines.append("### Overall Metrics")
    lines.append(f"- Total requests: {len(times)}")
    lines.append(f"- Mean: {statistics.mean(times):.0f}ms")
    lines.append(f"- Median (p50): {statistics.median(times):.0f}ms")

    quantiles = statistics.quantiles(times, n=100)
    lines.append(f"- P95: {quantiles[94]:.0f}ms")
    lines.append(f"- P99: {quantiles[98]:.0f}ms")
    lines.append(f"- Max: {max(times)}ms")

    slow_count = sum(1 for t in times if t > 1000)
    lines.append(f"- Slow requests (>1000ms): {slow_count} ({slow_count/len(times)*100:.1f}%)")

    endpoint_times = defaultdict(list)
    for e in entries:
        key = f"{e['method']} {e['path']}"
        endpoint_times[key].append(e["response_time_ms"])

    lines.append("\n### Top 5 Slowest Endpoints (by p95)")
    endpoint_p95 = []
    for endpoint, t_list in endpoint_times.items():
        if len(t_list) >= 5:
            q = statistics.quantiles(t_list, n=100)
            endpoint_p95.append((endpoint, q[94], len(t_list)))

    endpoint_p95.sort(key=lambda x: x[1], reverse=True)
    for endpoint, p95, count in endpoint_p95[:5]:
        lines.append(f"- {endpoint}: p95={p95:.0f}ms (n={count})")

    lines.append("\n### Hourly Mean Response Time")
    hourly = defaultdict(list)
    for e in entries:
        hour = e["timestamp"][11:13]
        hourly[hour].append(e["response_time_ms"])

    for hour in sorted(hourly.keys()):
        mean = statistics.mean(hourly[hour])
        lines.append(f"- {hour}:00: {mean:.0f}ms (n={len(hourly[hour])})")

    return "\n".join(lines)


def analyze_status_codes(date: str) -> str:
    entries = _filter_by_date(_read_log_file("access"), date)
    if not entries:
        return f"No access logs found for {date}."

    total = len(entries)
    groups = {"2xx": 0, "3xx": 0, "4xx": 0, "5xx": 0}
    for e in entries:
        status = e["status"]
        if 200 <= status < 300:
            groups["2xx"] += 1
        elif 300 <= status < 400:
            groups["3xx"] += 1
        elif 400 <= status < 500:
            groups["4xx"] += 1
        else:
            groups["5xx"] += 1

    lines = [f"## Status Code Analysis for {date}", ""]
    lines.append("### Status Code Distribution")
    for group, count in groups.items():
        pct = count / total * 100
        lines.append(f"- {group}: {count} ({pct:.1f}%)")

    error_rate = (groups["4xx"] + groups["5xx"]) / total * 100
    lines.append(f"\nOverall error rate: {error_rate:.1f}%")

    endpoint_5xx = Counter()
    endpoint_4xx = Counter()
    for e in entries:
        key = f"{e['method']} {e['path']}"
        if e["status"] >= 500:
            endpoint_5xx[key] += 1
        elif e["status"] >= 400:
            endpoint_4xx[key] += 1

    lines.append("\n### Top 5 Endpoints with 5xx Errors")
    for endpoint, count in endpoint_5xx.most_common(5):
        lines.append(f"- {endpoint}: {count}")

    lines.append("\n### Top 5 Endpoints with 4xx Errors")
    for endpoint, count in endpoint_4xx.most_common(5):
        lines.append(f"- {endpoint}: {count}")

    return "\n".join(lines)
