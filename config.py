import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent
DOT_ENV_PATH = PROJECT_ROOT / "dot.env"


def load_environment() -> None:
    if DOT_ENV_PATH.exists():
        load_dotenv(DOT_ENV_PATH)


def get_gemini_api_key() -> str:
    load_environment()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to dot.env or your environment."
        )
    return api_key

