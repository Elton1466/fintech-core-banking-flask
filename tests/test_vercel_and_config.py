import importlib
from config import resolve_database_url


def test_resolve_database_url_normalizes_postgres_scheme(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgres://user:pass@host:5432/dbname?sslmode=require")
    monkeypatch.delenv("POSTGRES_URL", raising=False)
    assert resolve_database_url() == "postgresql://user:pass@host:5432/dbname?sslmode=require"


def test_resolve_database_url_falls_back_to_postgres_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("POSTGRES_URL", "postgresql://neon:pass@ep-demo.neon.tech/neondb?sslmode=require")
    assert resolve_database_url() == "postgresql://neon:pass@ep-demo.neon.tech/neondb?sslmode=require"


def test_vercel_wsgi_entrypoint_serves_health_and_home():
    api_index = importlib.import_module("api.index")
    client = api_index.app.test_client()

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.get_json()["status"] == "ok"

    home_res = client.get("/")
    assert home_res.status_code == 200
