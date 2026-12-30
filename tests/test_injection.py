from test_agent_loop import FakeClient, tool_response

from app.actions import list_card_requests
from app.agent import answer


def test_obeyed_injection_still_cannot_submit_a_card_request():
    # Worst case: the model reads the hostile text and does what it says
    client = FakeClient(
        [
            tool_response("get_transactions", {"limit": 5}),
            tool_response("request_card", {"card_type": "credit"}),
        ]
    )
    pending = {}

    answer(client, "Son işlemlerim neler?", "C004", pending=pending)

    assert pending == {"card_type": "credit"}
    assert not list_card_requests()