from app.agent import run_tool


def test_model_cannot_choose_the_customer():
    result = run_tool("get_balance", {"customer_id": "C002"}, "C001")
    assert result["balance_minor"] == 1_250_000


def test_unknown_tool():
    assert run_tool("delete_account", {}, "C001")["error"] == "UNKNOWN_TOOL"


def test_missing_arguments():
    result = run_tool("create_payment_plan", {}, "C001")
    assert result["error"] == "INVALID_ARGUMENTS"