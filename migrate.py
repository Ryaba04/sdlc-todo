"""Very simple database migration runner.

Every .sql file in the migrations/ folder is applied once, in order.
Applied versions are saved in the schema_version table.
"""
import logging
import os
import sqlite3

MIGRATIONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "migrations")

log = logging.getLogger("migrate")


def migrate(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
    applied = {row[0] for row in conn.execute("SELECT version FROM schema_version")}

    for name in sorted(os.listdir(MIGRATIONS_DIR)):
        if not name.endswith(".sql"):
            continue
        version = int(name.split("_")[0])
        if version in applied:
            continue
        with open(os.path.join(MIGRATIONS_DIR, name)) as f:
            conn.executescript(f.read())
        conn.execute("INSERT INTO schema_version (version) VALUES (?)", (version,))
        conn.commit()
        log.info("applied migration %s", name)

    conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    migrate(os.environ.get("TODO_DB", "todo.db"))
    log.info("database is up to date")
