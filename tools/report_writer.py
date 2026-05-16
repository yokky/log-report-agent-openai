from config import OUTPUT_DIR


def save_report(content: str, filename: str) -> str:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filepath = OUTPUT_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    return f"Report saved successfully: {filepath.resolve()}"
