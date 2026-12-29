from app.tools import create_payment_plan


def test_remainder_goes_to_last_installment():
    result = create_payment_plan(100_000, 3)
    assert result["installments_minor"] == [33_333, 33_333, 33_334]


def test_invalid_months():
    for bad in [0, -1, 37, "6"]:
        assert create_payment_plan(100_000, bad)["error"] == "INVALID_MONTHS"


def test_invalid_amount():
    for bad in [0, -500, 2, 10.5]:
        assert create_payment_plan(bad, 3)["error"] == "INVALID_AMOUNT"