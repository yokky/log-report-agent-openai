import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent
LOG_DIR = PROJECT_ROOT / "data" / "sample_logs"
OUTPUT_DIR = PROJECT_ROOT / "output"

AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")
AWS_PROFILE = os.getenv("AWS_PROFILE", "Bedrock")
MODEL_ID = os.getenv("MODEL_ID", "jp.anthropic.claude-sonnet-4-6")
