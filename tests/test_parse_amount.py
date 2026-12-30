from app.agent import run_tool
from app.money import parse_try
from eval.checks import check


def test_parses_lira_text():
    assert parse_try("6000") == 600_000
    assert parse_try("2500.5") == 250_050
    assert parse_try("999.99") == 99_999
    assert parse_try("450,50") == 45_050
    assert parse_try("2500,5") == 250_050


def test_rejects_ambiguous_text():
    for text in ["1.250", "1,250", "2.500,5", "-5", "", None, 6000]:
        assert parse_try(text) is None


def test_tool_converts_lira_to_minor_units():
    result = run_tool("create_payment_plan", {"amount": "2500.5", "months": 2}, "C001")
    assert result["installments_minor"] == [125_025, 125_025]


def test_eval_compares_amounts_by_value():
    expected = {"name": "create_payment_plan", "args": {"amount_minor": 600_000, "months": 6}}
    made = {"name": "create_payment_plan", "args": {"amount": "6000.00", "months": 6}}
    assert check({"calls": [expected]}, [made], "") == []