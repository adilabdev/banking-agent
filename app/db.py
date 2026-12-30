import os
import sqlite3

DEFAULT_PATH = "bank.db"
SCHEMA = """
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
"""


def connect():
    connection = sqlite3.connect(os.getenv("BANK_DB", DEFAULT_PATH))
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection