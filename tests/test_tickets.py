import os
import sqlite3
from contextlib import closing

from app.db import MIGRATIONS
from app.escalation import close_ticket, list_tickets, open_ticket


def test_closed_ticket_does_not_block_a_new_one():
    first = open_ticket("C001", "lost_or_stolen_card")
    assert close_ticket(1)
    second = open_ticket("C001", "lost_or_stolen_card")
    assert second["ticket_id"] != first["ticket_id"]
    assert [t["status"] for t in list_tickets()] == ["closed", "open"]


def test_closing_twice_reports_nothing_to_close():
    open_ticket("C001", "wants_human")
    assert close_ticket(1)
    assert not close_ticket(1)


def test_migration_keeps_old_tickets():
    # Build a database the way the previous version of the code left it
    with closing(sqlite3.connect(os.environ["BANK_DB"])) as db:
        db.executescript(MIGRATIONS[0])
        db.execute(
            "INSERT INTO tickets (customer_id, reason) VALUES ('C001', 'wants_human')"
        )
        db.commit()

    assert list_tickets() == [
        {"id": 1, "customer_id": "C001", "reason": "wants_human", "status": "open"}
    ]