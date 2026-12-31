from contextlib import closing

from app.db import connect

REASONS = {"lost_or_stolen_card", "unrecognized_transaction", "wants_human", "card_cancellation"}


def open_ticket(customer_id, reason):
    if reason not in REASONS:
        return {"ok": False, "error": "INVALID_REASON"}
    with closing(connect()) as db, db:
        db.execute(
            "INSERT OR IGNORE INTO tickets (customer_id, reason) VALUES (?, ?)",
            (customer_id, reason),
        )
        row = db.execute(
            "SELECT id FROM tickets "
            "WHERE customer_id = ? AND reason = ? AND status = 'open'",
            (customer_id, reason),
        ).fetchone()
    return {"ok": True, "ticket_id": f"T{row['id']:04d}", "reason": reason}

def close_ticket(number):
    with closing(connect()) as db, db:
        cursor = db.execute(
            "UPDATE tickets SET status = 'closed' WHERE id = ? AND status = 'open'",
            (number,),
        )
    return cursor.rowcount == 1

def list_tickets():
    with closing(connect()) as db:
        return [dict(row) for row in db.execute("SELECT * FROM tickets ORDER BY id")]

def handoff_message(ticket):
    message = (
        "Talebinizi müşteri temsilcisine ilettim. "
        f"Kayıt numaranız: {ticket['ticket_id']}."
    )
    if ticket["reason"] in ("lost_or_stolen_card", "card_cancellation"):
        message += " Kartınız henüz kapatılmadı; bunu temsilci yapacak."
    return message