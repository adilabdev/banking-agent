from app.tools import get_balance


def test_returns_balance():
    result = get_balance("C001")
    assert result == {"ok": True, "balance_minor": 1_250_000}


def test_unknown_customer():
    result = get_balance("UNKNOWN")
    assert result == {"ok": False, "error": "CUSTOMER_NOT_FOUND"}



def test_second_customer_balance():
    result = get_balance("C002")
    assert result == {"ok": True, "balance_minor": 50_000} 
       