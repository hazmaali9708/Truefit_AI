import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-development-secret-key")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per request
    UPLOAD_FOLDER = str(BASE_DIR / "static" / "uploads")
    RESULT_FOLDER = str(BASE_DIR / "static" / "results")
    DATABASE = str(BASE_DIR / "database" / "truefit.db")
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
