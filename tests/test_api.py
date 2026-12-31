import pytest
from fastapi.testclient import TestClient
from test_agent_loop import FakeClient, text_response, tool_response

from app import api
from app.actions import list_card_requests

client = TestClient(api.app)
C001 = {"Authorization": "Bearer test-token-c001"}
C002 = {"Authorization": "Bearer test-token-c002"}


@pytest.fixture(autouse=True)
def clean_state():
    api.SESSIONS.clear()
    yield
    api.app.dependency_overrides.clear()


def use_model(*responses):
    model = FakeClient(list(responses))
    api.app.dependency_overrides[api.get_client] = lambda: model
    return model


def send(message, headers=C001, **extra):
    return client.post("/chat", json={"message": message, **extra}, headers=headers)


def test_rejects_missing_or_wrong_token():
    use_model()
    for headers in [{}, {"Authorization": "Bearer wrong"}]:
        assert send("Bakiyem?", headers=headers).status_code == 401
    assert api.SESSIONS == {}


def test_customer_comes_from_the_token_not_the_body():
    use_model(text_response("ok"))
    response = send("Bakiyem?", headers=C002, customer_id="C001")
    assert response.json() == {"reply": "ok"}
    assert list(api.SESSIONS) == ["C002"]


def test_rejects_blank_message():
    use_model()
    assert send("   ").status_code == 422


def test_card_request_is_confirmed_in_a_second_request():
    use_model(tool_response("request_card", {"card_type": "debit"}))
    assert "onaylıyor" in send("Banka kartı istiyorum").json()["reply"]
    assert list_card_requests() == []

    assert "R0001" in send("evet").json()["reply"]
    assert list_card_requests()[0]["customer_id"] == "C001"


def test_another_customer_cannot_confirm_it():
    use_model(
        tool_response("request_card", {"card_type": "debit"}),
        text_response("Neyi onaylıyorsunuz?"),
    )
    send("Banka kartı istiyorum")
    send("evet", headers=C002)
    assert list_card_requests() == []
    
def test_serves_the_chat_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Banking Agent" in response.text