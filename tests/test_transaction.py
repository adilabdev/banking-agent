from app.tools import get_transactions


def test_newest_first_and_limited():
    result = get_transactions("C001", limit=2)
    names = [item["description"] for item in result["transactions"]]
    assert names == ["Groceries", "Rent"]


def test_customer_without_transactions():
    assert get_transactions("C002") == {"ok": True, "transactions": []}


def test_unknown_customer():
    assert get_transactions("UNKNOWN")["error"] == "CUSTOMER_NOT_FOUND"


def test_invalid_limit():
    for bad in [0, -1, 21, "3"]:
        assert get_transactions("C001", limit=bad)["error"] == "INVALID_LIMIT"