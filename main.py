import argparse
import sys

from prompts.templates import DAILY_REPORT_PROMPT, WEEKLY_REPORT_PROMPT


def main():
    parser = argparse.ArgumentParser(description="Log Report Agent - OpenAI GPT Function Calling")
    subparsers = parser.add_subparsers(dest="command")

    daily_parser = subparsers.add_parser("daily", help="Generate a daily report")
    daily_parser.add_argument("--date", required=True, help="Target date (YYYY-MM-DD)")

    weekly_parser = subparsers.add_parser("weekly", help="Generate a weekly report")
    weekly_parser.add_argument("--start", required=True, help="Start date (YYYY-MM-DD)")
    weekly_parser.add_argument("--end", required=True, help="End date (YYYY-MM-DD)")

    subparsers.add_parser("generate-samples", help="Generate sample log data")

    args = parser.parse_args()

    if args.command == "generate-samples":
        from data_generator import generate_sample_logs
        generate_sample_logs()

    elif args.command == "daily":
        from agent import run_agent
        prompt = DAILY_REPORT_PROMPT.format(date=args.date)
        run_agent(prompt)

    elif args.command == "weekly":
        from agent import run_agent
        prompt = WEEKLY_REPORT_PROMPT.format(start_date=args.start, end_date=args.end)
        run_agent(prompt)

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
