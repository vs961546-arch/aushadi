import os
import secrets
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

 
 
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DATABASE = {
        "host": os.getenv("MYSQL_HOST", "mysql-120e9e53-food-rush.a.aivencloud.com"),
        "port": int(os.getenv("MYSQL_PORT", "22433")),
        "user": os.getenv("MYSQL_USER", "avnadmin"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "Aushadhi"),
        "DB_SSL_CA" : os.getenv("DB_SSL_CA")
    }
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", str(5 * 1024 * 1024)))
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("FLASK_ENV") == "production"
    WTF_CSRF_TIME_LIMIT = None
    SESSION_COOKIE_NAME = "aushadhi_session"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8
    MAX_FORM_MEMORY_SIZE = 1024 * 1024

