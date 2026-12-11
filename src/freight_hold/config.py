from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY", "development-only-change-this-secret")
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "runtime" / "app.db")))
EXPORTS_DIR = Path(os.getenv("EXPORTS_DIR", str(BASE_DIR / "data" / "exports")))
COMPANY_FILES_DIR = Path(os.getenv("COMPANY_FILES_DIR", str(BASE_DIR / "data" / "company_files")))
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "disabled").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_API_BASE = os.getenv("TELEGRAM_API_BASE", "http://127.0.0.1:8082").rstrip("/")
SMTP_HOST = os.getenv("SMTP_HOST", "127.0.0.1")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1026"))
SMTP_FROM = os.getenv("SMTP_FROM", "freight-assistant@example.invalid")
REVIEW_REMINDER_MINUTES = int(os.getenv("REVIEW_REMINDER_MINUTES", "120"))
OCR_ENABLED = os.getenv("OCR_ENABLED", "true").lower() == "true"
