import pytest
from test_agent_loop import FakeClient, tool_response

from app.actions import CARD_REQUESTS
from app.agent import SERVICE_DOWN_MESSAGE, answer, run_tool
from app.chat import chat


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    CARD_REQUESTS.clear()
    monkeypatch.delenv("FAIL_TOOL", raising=False)


def test_broken_service_becomes_an_error_result(monkeypatch):
    monkeypatch.setenv("FAIL_TOOL", "get_balance")
    result = run_tool("get_balance", {}, "C001")
    assert result == {"ok": False, "error": "SERVICE_UNAVAILABLE"}


def test_code_answers_when_service_is_down(monkeypatch):
    monkeypatch.setenv("FAIL_TOOL", "get_balance")
    client = FakeClient([tool_response("get_balance")])
    assert answer(client, "Bakiyem?", "C001") == SERVICE_DOWN_MESSAGE
    assert client.requests == 1


def test_programming_errors_are_not_hidden(monkeypatch):
    def buggy(customer_id):
        raise ZeroDivisionError

    monkeypatch.setattr("app.agent.get_balance", buggy)
    with pytest.raises(ZeroDivisionError):
        run_tool("get_balance", {}, "C001")


def test_failed_submit_can_be_retried(monkeypatch):
    monkeypatch.setenv("FAIL_TOOL", "submit_card_request")
    client = FakeClient([tool_response("request_card", {"card_type": "debit"})])
    script = iter(["Banka kartı istiyorum", "evet", "evet", "çık"])
    written = []

    def read(prompt):
        if written and "doğrulayamadım" in written[-1]:
            monkeypatch.delenv("FAIL_TOOL")
        return next(script)

    chat(client, "C001", read=read, write=written.append)
    assert "doğrulayamadım" in written[1]
    assert "R0001" in written[2]
    assert len(CARD_REQUESTS) == 1


def test_cancel_after_failure_does_not_claim_it_was_not_sent(monkeypatch):
    monkeypatch.setenv("FAIL_TOOL", "submit_card_request")
    client = FakeClient([tool_response("request_card", {"card_type": "debit"})])
    script = iter(["Banka kartı istiyorum", "evet", "hayır", "çık"])
    written = []
    chat(client, "C001", read=lambda prompt: next(script), write=written.append)
    assert "belirsiz" in written[-1]