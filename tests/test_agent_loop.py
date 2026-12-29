from types import SimpleNamespace

from google.genai import types

from app.agent import MAX_STEPS, STEP_LIMIT_MESSAGE, answer
from app.chat import chat


def tool_response(name, args=None):
    call = SimpleNamespace(id="1", name=name, args=args or {})
    content = types.Content(role="model", parts=[])
    return SimpleNamespace(
        function_calls=[call],
        candidates=[SimpleNamespace(content=content)],
        text=None,
    )


def text_response(text):
    content = types.Content(role="model", parts=[types.Part(text=text)])
    return SimpleNamespace(
        function_calls=None,
        candidates=[SimpleNamespace(content=content)],
        text=text,
    )


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = 0
        self.sizes = []
        self.models = self

    def generate_content(self, model, contents, config):
        self.requests += 1
        self.sizes.append(len(contents))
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


def test_remembers_earlier_turns():
    client = FakeClient([text_response("Kaç ay?"), text_response("Tamam")])
    history = []
    answer(client, "3000 TL'yi taksitlendir", "C001", history=history)
    answer(client, "6 ay", "C001", history=history)
    assert client.sizes == [1, 3]
    assert len(history) == 4


def test_failed_turn_is_not_remembered():
    client = FakeClient([tool_response("get_balance")] * MAX_STEPS)
    history = []
    answer(client, "Bakiye", "C001", history=history)
    assert history == []


def test_chat_stops_on_exit_word():
    client = FakeClient([text_response("Merhaba")])
    messages = iter(["Selam", "", "çık"])
    written = []
    chat(client, "C001", read=lambda prompt: next(messages), write=written.append)
    assert written == ["Ajan: Merhaba"]
    assert client.requests == 1