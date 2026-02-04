from pathlib import Path

BASE_PROMPTS_DIR = Path(__file__).resolve().parent


def load_prompt(filename: str) -> str:
    path = BASE_PROMPTS_DIR / filename
    return path.read_text(encoding="utf-8")
