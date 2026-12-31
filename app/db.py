import os
import sqlite3
import threading

DEFAULT_PATH = "bank.db"
# Never edit a migration that has already run. Add a new one at the end.
MIGRATIONS = [
    """
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY,
        customer_id TEXT NOT NULL,
        reason TEXT NOT NULL,
        UNIQUE (customer_id, reason)
    );
    CREATE TABLE IF NOT EXISTS card_requests (
        id INTEGER PRIMARY KEY,
        customer_id TEXT NOT NULL,
        card_type TEXT NOT NULL,
        UNIQUE (customer_id, card_type)
    );
    """,
    """
    CREATE TABLE tickets_new (
        id INTEGER PRIMARY KEY,
        customer_id TEXT NOT NULL,
        reason TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed'))
    );
    INSERT INTO tickets_new (id, customer_id, reason)
        SELECT id, customer_id, reason FROM tickets;
    DROP TABLE tickets;
    ALTER TABLE tickets_new RENAME TO tickets;
    CREATE UNIQUE INDEX one_open_ticket
        ON tickets (customer_id, reason) WHERE status = 'open';
    """,
]
migration_lock = threading.Lock()


def migrate(connection):
    with migration_lock:
        done = connection.execute("PRAGMA user_version").fetchone()[0]
        for version, script in enumerate(MIGRATIONS[done:], start=done + 1):
            connection.executescript(
                f"BEGIN; {script} PRAGMA user_version = {version}; COMMIT;"
            )


def connect():
    connection = sqlite3.connect(os.getenv("BANK_DB", DEFAULT_PATH))
    connection.row_factory = sqlite3.Row
    try:
        migrate(connection)
    except sqlite3.Error:
        connection.close()
        raise
    return connection