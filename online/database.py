"""Transactional migrations for the dedicated local database."""
from hashlib import sha256
from pathlib import Path

import psycopg


def migrate(dsn):
    with psycopg.connect(dsn) as db:
        db.execute("SELECT pg_advisory_xact_lock(810103)")
        db.execute("""CREATE TABLE IF NOT EXISTS schema_migrations (
                   name text PRIMARY KEY, digest bytea NOT NULL)""")
        applied = dict(db.execute("SELECT name, digest FROM schema_migrations"))
        files = sorted(Path(__file__).with_name("migrations").glob("*.sql"))
        if set(applied) - {f.name for f in files}:
            raise RuntimeError("Unknown schema version")
        for file in files:
            sql = file.read_text(encoding="utf-8")
            digest = sha256(sql.encode()).digest()
            if file.name in applied:
                if applied[file.name] != digest:
                    raise RuntimeError(f"Changed migration {file.name}")
                continue
            db.execute(sql)
            db.execute("INSERT INTO schema_migrations VALUES (%s, %s)", (file.name, digest))
