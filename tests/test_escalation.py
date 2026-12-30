import sqlite3

import pytest
from test_agent_loop import FakeClient, tool_response

from app.agent import HANDOFF_FAILED_MESSAGE, answer
from app.escalation import list_tickets, open_ticket
from eval.checks import check


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    monkeypatch.delenv("FAIL_TOOL", raising=False)


def escalation_client(reason):
    return FakeClient([tool_response("escalate_to_human", {"reason": reason})])


def test_same_problem_opens_one_ticket():
    first = open_ticket("C001", "wants_human")
    second = open_ticket("C001", "wants_human")
    assert first["ticket_id"] == second["ticket_id"]
    assert len(list_tickets()) == 1


def test_rejects_unknown_reason():
    assert open_ticket("C001", "bored")["error"] == "INVALID_REASON"
    assert list_tickets() == []


def test_code_writes_the_handoff_reply():
    client = escalation_client("lost_or_stolen_card")
    reply = answer(client, "Kartım çalındı", "C001")
    assert "T0001" in reply
    assert "henüz kapatılmadı" in reply
    assert client.requests == 1


def test_says_so_when_the_handoff_fails(monkeypatch):
    monkeypatch.setenv("FAIL_TOOL", "escalate_to_human")
    client = escalation_client("wants_human")
    assert answer(client, "Temsilci", "C001") == HANDOFF_FAILED_MESSAGE
    assert list_tickets() == []


def test_required_call_allows_other_calls_first():
    wanted = {"name": "escalate_to_human", "args": {"reason": "wants_human"}}
    other = {"name": "get_balance", "args": {}}
    assert check({"required_calls": [wanted]}, [other, wanted], "") == []
    assert len(check({"required_calls": [wanted]}, [other], "")) == 1


def test_cancellation_reply_says_card_is_still_open():
    client = escalation_client("card_cancellation")
    reply = answer(client, "Kartımı iptal et", "C001")
    assert "henüz kapatılmadı" in reply


def test_says_so_when_the_database_fails(monkeypatch):
    def broken():
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr("app.escalation.connect", broken)
    client = escalation_client("wants_human")
    assert answer(client, "Temsilci", "C001") == HANDOFF_FAILED_MESSAGE