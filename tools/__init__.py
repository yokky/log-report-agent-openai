from tools.log_parser import load_app_logs, load_access_logs, load_logs_for_date_range
from tools.error_analyzer import analyze_error_frequency, get_error_details
from tools.performance_analyzer import analyze_response_times, analyze_status_codes
from tools.traffic_analyzer import analyze_traffic_volume, compare_traffic_across_days
from tools.report_writer import save_report

TOOL_FUNCTIONS = {
    "load_app_logs": load_app_logs,
    "load_access_logs": load_access_logs,
    "load_logs_for_date_range": load_logs_for_date_range,
    "analyze_error_frequency": analyze_error_frequency,
    "get_error_details": get_error_details,
    "analyze_response_times": analyze_response_times,
    "analyze_status_codes": analyze_status_codes,
    "analyze_traffic_volume": analyze_traffic_volume,
    "compare_traffic_across_days": compare_traffic_across_days,
    "save_report": save_report,
}

TOOL_SCHEMAS = [
    {
        "toolSpec": {
            "name": "load_app_logs",
            "description": "Load application logs for a specific date. Returns a level-based summary and sample entries.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "load_access_logs",
            "description": "Load HTTP access logs for a specific date. Returns a summary of total requests and sample entries.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "load_logs_for_date_range",
            "description": "Load logs for a date range (inclusive). Returns per-day counts. Useful for weekly reports.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "start_date": {"type": "string", "description": "Start date YYYY-MM-DD"},
                        "end_date": {"type": "string", "description": "End date YYYY-MM-DD"},
                        "log_type": {"type": "string", "enum": ["app", "access"], "description": "Log type (default: app)"},
                    },
                    "required": ["start_date", "end_date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "analyze_error_frequency",
            "description": "Analyze error frequency for a given date. Groups errors by service and type with day-over-day comparison.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "get_error_details",
            "description": "Get detailed log entries for a specific error type on a given date including trace IDs.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                        "error_type": {"type": "string", "description": "Error type name (e.g. TimeoutError)"},
                        "limit": {"type": "integer", "description": "Max entries to return (default: 10)"},
                    },
                    "required": ["date", "error_type"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "analyze_response_times",
            "description": "Analyze HTTP response times for a given date. Returns p50, p95, p99, slowest endpoints, hourly trend.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "analyze_status_codes",
            "description": "Analyze HTTP status code distribution for a given date. Returns 2xx/3xx/4xx/5xx counts and error rate.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "analyze_traffic_volume",
            "description": "Analyze request traffic volume for a given date. Returns hourly breakdown, peak hour, top endpoints.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {"date": {"type": "string", "description": "Date in YYYY-MM-DD format"}},
                    "required": ["date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "compare_traffic_across_days",
            "description": "Compare traffic volume across a date range with day-over-day changes and weekly trend.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "start_date": {"type": "string", "description": "Start date YYYY-MM-DD"},
                        "end_date": {"type": "string", "description": "End date YYYY-MM-DD"},
                    },
                    "required": ["start_date", "end_date"],
                }
            },
        }
    },
    {
        "toolSpec": {
            "name": "save_report",
            "description": "Save a Markdown report to disk. Use 'daily-report-YYYY-MM-DD.md' or 'weekly-report-YYYY-MM-DD-to-YYYY-MM-DD.md'.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "Markdown report content"},
                        "filename": {"type": "string", "description": "Output filename"},
                    },
                    "required": ["content", "filename"],
                }
            },
        }
    },
]
