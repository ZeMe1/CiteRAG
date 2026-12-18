import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"
PAPERS_PATH = DATA_DIR / "papers.csv"
QUESTIONS_PATH = DATA_DIR / "test_questions.csv"
PREDICTIONS_PATH = RESULTS_DIR / "predictions.csv"
GRADED_PATH = RESULTS_DIR / "graded_predictions.csv"

TOP_K = 3
EMBED_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "gemini-3.1-flash-lite"


def get_api_key() -> str:
    """Чтение GEMINI_API_KEY из Colab Secrets с переходом на локальный .env."""
    try:
        from google.colab import userdata  # type: ignore
        key = userdata.get("GEMINI_API_KEY")
        if key:
            return key.strip()
    except Exception:
        pass
    load_dotenv(BASE_DIR / ".env")
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Не найден GEMINI_API_KEY ни в Colab Secrets, ни в .env")
    return key
