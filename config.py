import os
import secrets
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DATABASE_URL = os.getenv("DATABASE_URL")
    POSTGRESQL_HOST = os.getenv("POSTGRESQL_HOST", "localhost")
    POSTGRESQL_PORT = int(os.getenv("POSTGRESQL_PORT", "5432"))
    POSTGRESQL_USER = os.getenv("POSTGRESQL_USER", "postgres")
    POSTGRESQL_PASSWORD = os.getenv("POSTGRESQL_PASSWORD", "")
    POSTGRESQL_DATABASE = os.getenv("POSTGRESQL_DATABASE", "fintech_banking")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
