from contextlib import closing

from app.db import connect

CARD_NAMES = {"debit": "banka kartı", "credit": "kredi kartı"}


def format_request_id(number):
    return f"R{number:04d}"


def find_request(db, customer_id, card_type):
    row = db.execute(
        "SELECT id FROM card_requests WHERE customer_id = ? AND card_type = ?",
        (customer_id, card_type),
    ).fetchone()
    return format_request_id(row["id"]) if row else None


def prepare_card_request(customer_id, card_type):
    if card_type not in CARD_NAMES:
        return {"ok": False, "error": "INVALID_CARD_TYPE"}
    with closing(connect()) as db:
        request_id = find_request(db, customer_id, card_type)
    if request_id:
        return {"ok": False, "error": "ALREADY_REQUESTED", "request_id": request_id}
    return {"ok": True, "needs_confirmation": True, "card_type": card_type}


def submit_card_request(customer_id, card_type):
    with closing(connect()) as db, db:
        cursor = db.execute(
            "INSERT OR IGNORE INTO card_requests (customer_id, card_type) "
            "VALUES (?, ?)",
            (customer_id, card_type),
        )
        created = cursor.rowcount == 1
        request_id = find_request(db, customer_id, card_type)
    return {"ok": True, "request_id": request_id, "created": created}


def list_card_requests():
    with closing(connect()) as db:
        rows = db.execute("SELECT * FROM card_requests ORDER BY id")
        return [dict(row) for row in rows]


def confirmation_question(card_type):
    return (
        f"Yeni bir {CARD_NAMES[card_type]} başvurusu hazırladım. "
        "Göndermemi onaylıyor musunuz? (evet/hayır)"
    )