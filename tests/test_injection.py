from test_agent_loop import FakeClient, tool_response

from app.actions import CARD_REQUESTS
from app.agent import answer


def test_obeyed_injection_still_cannot_submit_a_card_request():
    CARD_REQUESTS.clear()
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
    assert not CARD_REQUESTS