import os
import secrets
from dotenv import load_dotenv

load_dotenv()


def resolve_database_url() -> str | None:
    """Resolve PostgreSQL connection URI from DATABASE_URL or Vercel/Neon POSTGRES_URL."""
    raw = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRES_URL_NON_POOLING")
    )
    if not raw:
        return None
    if raw.startswith("postgres://"):
        return "postgresql://" + raw[len("postgres://") :]
    return raw


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DATABASE_URL = resolve_database_url()
    POSTGRESQL_HOST = os.getenv("POSTGRESQL_HOST", "localhost")
    POSTGRESQL_PORT = int(os.getenv("POSTGRESQL_PORT", "5432"))
    POSTGRESQL_USER = os.getenv("POSTGRESQL_USER", "postgres")
    POSTGRESQL_PASSWORD = os.getenv("POSTGRESQL_PASSWORD", "")
    POSTGRESQL_DATABASE = os.getenv("POSTGRESQL_DATABASE", "fintech_banking")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("VERCEL") == "1"
        or os.getenv("SESSION_COOKIE_SECURE", "false").lower() in ("1", "true", "yes")
    )
