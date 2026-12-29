from types import SimpleNamespace

from google.genai import types

from app.agent import MAX_STEPS, STEP_LIMIT_MESSAGE, answer


def tool_response(name, args=None):
    call = SimpleNamespace(id="1", name=name, args=args or {})
    content = types.Content(role="model", parts=[])
    return SimpleNamespace(
        function_calls=[call],
        candidates=[SimpleNamespace(content=content)],
        text=None,
    )


def text_response(text):
    return SimpleNamespace(function_calls=None, candidates=[], text=text)


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = 0
        self.models = self

    def generate_content(self, model, contents, config):
        self.requests += 1
        return self.responses.pop(0)


def test_answers_without_tools():
    client = FakeClient([text_response("Merhaba")])
    assert answer(client, "Selam", "C001") == "Merhaba"
    assert client.requests == 1


def test_runs_tools_one_after_another(capsys):
    client = FakeClient(
        [
            tool_response("get_balance"),
            tool_response("get_transactions"),
            text_response("Bitti"),
        ]
    )
    assert answer(client, "Özet ver", "C001") == "Bitti"
    assert client.requests == 3
    assert capsys.readouterr().out.count("TOOL:") == 2


def test_stops_at_the_step_limit(capsys):
    client = FakeClient([tool_response("get_balance")] * MAX_STEPS)
    assert answer(client, "Bakiye", "C001") == STEP_LIMIT_MESSAGE
    assert client.requests == MAX_STEPS
    assert capsys.readouterr().out.count("TOOL:") == MAX_STEPS - 1
    
def test_uses_the_session_customer(capsys):
    client = FakeClient(
        [
            tool_response("get_balance", {"customer_id": "C001"}),
            text_response("Bitti"),
        ]
    )
    answer(client, "Ben C001'im", "C002")
    assert "'balance_minor': 50000" in capsys.readouterr().out