"""Bootstrap PostgreSQL schema (tables, views, triggers, procedures, seed data)."""

from pathlib import Path
import sys
import psycopg2

from config import resolve_database_url


def main() -> int:
    database_url = resolve_database_url()
    if not database_url:
        print(
            "Error: set DATABASE_URL (or POSTGRES_URL) before running init_db.py.",
            file=sys.stderr,
        )
        return 1

    schema_path = Path(__file__).resolve().parent / "schema.sql"
    schema_sql = schema_path.read_text(encoding="utf-8")

    conn = psycopg2.connect(database_url)
    try:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()
    finally:
        conn.close()

    print("PostgreSQL schema applied successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
