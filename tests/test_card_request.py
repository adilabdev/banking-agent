import pytest
from test_agent_loop import FakeClient, text_response, tool_response

from app.actions import list_card_requests, submit_card_request
from app.agent import answer, run_tool
from app.chat import chat
from app.tool_schemas import TOOLS


def card_client():
    return FakeClient([tool_response("request_card", {"card_type": "debit"})])


def talk(client, *messages):
    lines = iter([*messages, "çık"])
    written = []
    chat(client, "C001", read=lambda prompt: next(lines), write=written.append)
    return written


def test_tool_only_prepares():
    result = run_tool("request_card", {"card_type": "debit"}, "C001")
    assert result["needs_confirmation"]
    assert list_card_requests() == []


def test_model_has_no_tool_to_submit():
    result = run_tool("submit_card_request", {"card_type": "debit"}, "C001")
    assert result["error"] == "UNKNOWN_TOOL"


def test_code_writes_the_confirmation_question():
    client = card_client()
    pending = {}
    reply = answer(client, "Kart istiyorum", "C001", pending=pending)
    assert "onaylıyor musunuz" in reply
    assert pending == {"card_type": "debit"}
    assert client.requests == 1


def test_yes_submits_the_request():
    written = talk(card_client(), "Banka kartı istiyorum", "evet")
    assert len(list_card_requests()) == 1
    assert "R0001" in written[-1]


def test_anything_else_does_not_submit():
    talk(card_client(), "Banka kartı istiyorum", "hayır")
    assert list_card_requests() == []


def test_same_request_is_not_created_twice():
    first = submit_card_request("C001", "debit")
    second = submit_card_request("C001", "debit")
    assert second["request_id"] == first["request_id"]
    assert len(list_card_requests()) == 1


def test_model_is_told_about_every_tool():
    names = [tool.name for tool in TOOLS.function_declarations]
    assert names == [
        "get_balance",
        "get_transactions",
        "create_payment_plan",
        "request_card",
        "escalate_to_human",
    ]


def test_unclear_answer_asks_again():
    written = talk(card_client(), "Banka kartı istiyorum", "olur", "hayır")
    assert "'evet' ya da 'hayır'" in written[-2]
    assert written[-1] == "Ajan: Başvuru gönderilmedi."
    assert list_card_requests() == []


def test_existing_request_does_not_ask_again():
    submit_card_request("C001", "debit")
    result = run_tool("request_card", {"card_type": "debit"}, "C001")
    assert result["error"] == "ALREADY_REQUESTED"
    assert result["request_id"] == "R0001"
    assert run_tool("request_card", {"card_type": "credit"}, "C001")["needs_confirmation"]


def test_requests_get_different_numbers():
    first = submit_card_request("C001", "debit")
    second = submit_card_request("C002", "debit")
    assert first["created"] and second["created"]
    assert first["request_id"] != second["request_id"]