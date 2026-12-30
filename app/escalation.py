REASONS = {"lost_or_stolen_card", "unrecognized_transaction", "wants_human", "card_cancellation"}
TICKETS = []


def open_ticket(customer_id, reason):
    if reason not in REASONS:
        return {"ok": False, "error": "INVALID_REASON"}
    for ticket in TICKETS:
        if (ticket["customer_id"], ticket["reason"]) == (customer_id, reason):
            return {"ok": True, "ticket_id": ticket["ticket_id"], "reason": reason}
    ticket_id = f"T{len(TICKETS) + 1:04d}"
    TICKETS.append(
        {"ticket_id": ticket_id, "customer_id": customer_id, "reason": reason}
    )
    return {"ok": True, "ticket_id": ticket_id, "reason": reason}


def handoff_message(ticket):
    message = (
        "Talebinizi müşteri temsilcisine ilettim. "
        f"Kayıt numaranız: {ticket['ticket_id']}."
    )
    if ticket["reason"] in ("lost_or_stolen_card", "card_cancellation"):
        message += " Kartınız henüz kapatılmadı; bunu temsilci yapacak."
    return message