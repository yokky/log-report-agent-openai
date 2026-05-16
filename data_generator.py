import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from config import LOG_DIR


SERVICES = ["api-gateway", "auth-service", "user-service", "payment-service", "db-pool", "notification-service"]
ERROR_TYPES = {
    "auth-service": ["TokenExpiredError", "InvalidCredentialsError", "RateLimitError"],
    "payment-service": ["TimeoutError", "PaymentDeclinedError", "StripeAPIError"],
    "db-pool": ["ConnectionResetError", "PoolExhaustedError"],
    "user-service": ["ValidationError", "DuplicateEmailError"],
    "api-gateway": ["RouteNotFoundError", "RequestTooLargeError"],
    "notification-service": ["SMTPConnectionError", "TemplateRenderError"],
}
ENDPOINTS = [
    ("GET", "/api/users/me"),
    ("GET", "/api/users"),
    ("POST", "/api/auth/login"),
    ("POST", "/api/auth/register"),
    ("GET", "/api/products"),
    ("GET", "/api/products/{id}"),
    ("POST", "/api/payments/charge"),
    ("GET", "/api/orders"),
    ("POST", "/api/orders"),
    ("GET", "/api/notifications"),
    ("PUT", "/api/users/profile"),
    ("DELETE", "/api/users/sessions"),
]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)",
    "curl/7.88.1",
    "PostmanRuntime/7.32.3",
]


def _random_ip():
    return f"{random.choice([10, 172, 192])}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"


def _traffic_weight(hour: int) -> float:
    if 2 <= hour <= 5:
        return 0.2
    elif 6 <= hour <= 8:
        return 0.6
    elif 9 <= hour <= 11:
        return 1.0
    elif 12 <= hour <= 14:
        return 1.2
    elif 15 <= hour <= 17:
        return 1.0
    elif 18 <= hour <= 20:
        return 0.8
    elif 21 <= hour <= 23:
        return 0.5
    else:
        return 0.3


def generate_app_log_entry(ts: datetime) -> dict:
    level_weights = {"INFO": 60, "WARN": 20, "ERROR": 15, "DEBUG": 3, "FATAL": 2}
    level = random.choices(list(level_weights.keys()), weights=list(level_weights.values()))[0]
    service = random.choice(SERVICES)

    entry = {
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S.") + f"{random.randint(0, 999):03d}Z",
        "level": level,
        "service": service,
    }

    if level == "ERROR" or level == "FATAL":
        error_type = random.choice(ERROR_TYPES[service])
        entry["message"] = f"{error_type}: operation failed"
        entry["error"] = error_type
        entry["trace_id"] = f"trace-{random.randint(10000, 99999)}"
    elif level == "WARN":
        warnings = [
            "Connection pool near capacity",
            "Slow query detected (>500ms)",
            "Retry attempt 2/3",
            "Memory usage above 80%",
            "Rate limit threshold approaching",
        ]
        entry["message"] = random.choice(warnings)
    else:
        infos = [
            "Request processed successfully",
            "User session created",
            "Cache hit for key",
            "Health check passed",
            "Background job completed",
            "Database migration applied",
            "Configuration reloaded",
        ]
        entry["message"] = random.choice(infos)

    return entry


def generate_access_log_entry(ts: datetime) -> dict:
    method, path = random.choice(ENDPOINTS)
    response_time = random.lognormvariate(3.5, 1.0)
    response_time = min(max(int(response_time), 5), 10000)

    if path == "/api/payments/charge":
        response_time = int(response_time * 2.5)

    status_weights = {200: 70, 201: 10, 301: 3, 400: 5, 401: 4, 403: 2, 404: 3, 500: 2, 503: 1}
    status = random.choices(list(status_weights.keys()), weights=list(status_weights.values()))[0]

    if status >= 500:
        response_time = max(response_time, random.randint(1000, 5000))

    return {
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S.") + f"{random.randint(0, 999):03d}Z",
        "method": method,
        "path": path,
        "status": status,
        "response_time_ms": response_time,
        "ip": _random_ip(),
        "user_agent": random.choice(USER_AGENTS),
    }


def generate_sample_logs(days: int = 7, base_date: str = "2026-05-08"):
    random.seed(42)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    start = datetime.strptime(base_date, "%Y-%m-%d")
    app_logs = []
    access_logs = []

    for day_offset in range(days):
        current_date = start + timedelta(days=day_offset)
        is_spike_day = day_offset == 3  # Day 4 has error spike

        for hour in range(24):
            weight = _traffic_weight(hour)
            app_count = int(random.gauss(30 * weight, 5))
            access_count = int(random.gauss(200 * weight, 20))

            if is_spike_day and 14 <= hour <= 16:
                app_count = int(app_count * 2.5)

            for _ in range(max(app_count, 1)):
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                ts = current_date.replace(hour=hour, minute=minute, second=second)
                entry = generate_app_log_entry(ts)
                if is_spike_day and 14 <= hour <= 16 and random.random() < 0.4:
                    entry["level"] = "ERROR"
                    entry["service"] = "payment-service"
                    entry["error"] = "TimeoutError"
                    entry["message"] = "TimeoutError: Stripe API timeout after 30s"
                    entry["trace_id"] = f"trace-{random.randint(10000, 99999)}"
                app_logs.append(entry)

            for _ in range(max(access_count, 1)):
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                ts = current_date.replace(hour=hour, minute=minute, second=second)
                entry = generate_access_log_entry(ts)
                if is_spike_day and 14 <= hour <= 16 and random.random() < 0.3:
                    entry["status"] = 503
                    entry["response_time_ms"] = random.randint(5000, 10000)
                access_logs.append(entry)

    app_logs.sort(key=lambda x: x["timestamp"])
    access_logs.sort(key=lambda x: x["timestamp"])

    app_log_path = LOG_DIR / "app.log"
    with open(app_log_path, "w", encoding="utf-8") as f:
        for entry in app_logs:
            f.write(json.dumps(entry) + "\n")

    access_log_path = LOG_DIR / "access.log"
    with open(access_log_path, "w", encoding="utf-8") as f:
        for entry in access_logs:
            f.write(json.dumps(entry) + "\n")

    print(f"Generated {len(app_logs)} app log entries -> {app_log_path}")
    print(f"Generated {len(access_logs)} access log entries -> {access_log_path}")


if __name__ == "__main__":
    generate_sample_logs()
