import psycopg2
import psycopg2.extras
from flask import current_app, g


def get_db():
    """Cria ou reutiliza a conexão PostgreSQL vinculada ao contexto da requisição Flask."""
    if "db" not in g:
        database_url = current_app.config.get("DATABASE_URL")
        if database_url:
            g.db = psycopg2.connect(
                database_url,
                cursor_factory=psycopg2.extras.DictCursor,
            )
        else:
            g.db = psycopg2.connect(
                host=current_app.config["POSTGRESQL_HOST"],
                port=current_app.config.get("POSTGRESQL_PORT", 5432),
                dbname=current_app.config["POSTGRESQL_DATABASE"],
                user=current_app.config["POSTGRESQL_USER"],
                password=current_app.config["POSTGRESQL_PASSWORD"],
                cursor_factory=psycopg2.extras.DictCursor,
            )
    return g.db


def close_db(e=None):
    """Fecha a conexão PostgreSQL ao final do contexto da requisição."""
    database = g.pop("db", None)
    if database is not None:
        database.close()


def init_app(app):
    app.teardown_appcontext(close_db)
