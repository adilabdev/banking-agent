import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from google.genai import errors

from app.model import MODEL, make_client

OK_BODY = {"candidates": [{"content": {"role": "model", "parts": [{"text": "OK"}]}}]}


@pytest.fixture
def fake_api():
    statuses = []
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            status = statuses.pop(0)
            seen.append(status)
            body = OK_BODY if status == 200 else {"error": {"code": status}}
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    client = make_client(
        delay=0,
        api_key="test-key",
        base_url=f"http://127.0.0.1:{server.server_port}",
    )
    yield client, statuses, seen
    server.shutdown()
    server.server_close()


def ask(client):
    return client.models.generate_content(model=MODEL, contents="Hi").text


def test_retries_a_temporary_error(fake_api):
    client, statuses, seen = fake_api
    statuses.extend([503, 503, 200])
    assert ask(client) == "OK"
    assert seen == [503, 503, 200]


def test_gives_up_after_four_attempts(fake_api):
    client, statuses, seen = fake_api
    statuses.extend([503] * 10)
    with pytest.raises(errors.ServerError):
        ask(client)
    assert len(seen) == 4


def test_does_not_retry_a_bad_request(fake_api):
    client, statuses, seen = fake_api
    statuses.extend([400, 200])
    with pytest.raises(errors.ClientError):
        ask(client)
    assert seen == [400]