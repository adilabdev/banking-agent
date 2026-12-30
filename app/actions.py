CARD_NAMES = {"debit": "banka kartı", "credit": "kredi kartı"}
CARD_REQUESTS = []


def find_request(customer_id, card_type):
    for request in CARD_REQUESTS:
        if (request["customer_id"], request["card_type"]) == (customer_id, card_type):
            return request
    return None


def prepare_card_request(customer_id, card_type):
    if card_type not in CARD_NAMES:
        return {"ok": False, "error": "INVALID_CARD_TYPE"}
    existing = find_request(customer_id, card_type)
    if existing:
        return {
            "ok": False,
            "error": "ALREADY_REQUESTED",
            "request_id": existing["request_id"],
        }
    return {"ok": True, "needs_confirmation": True, "card_type": card_type}


def submit_card_request(customer_id, card_type):
    existing = find_request(customer_id, card_type)
    if existing:
        return {"ok": True, "request_id": existing["request_id"], "created": False}
    request_id = f"R{len(CARD_REQUESTS) + 1:04d}"
    CARD_REQUESTS.append(
        {"request_id": request_id, "customer_id": customer_id, "card_type": card_type}
    )
    return {"ok": True, "request_id": request_id, "created": True}


def confirmation_question(card_type):
    return (
        f"Yeni bir {CARD_NAMES[card_type]} başvurusu hazırladım. "
        "Göndermemi onaylıyor musunuz? (evet/hayır)"
    )