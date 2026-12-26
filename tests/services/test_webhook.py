import json

import httpx
import pytest

from py_connect_test.services.webhook import send_alert
from py_connect_test.settings import AlertSettings


def test_send_alert_preserves_webhook_path_and_posts_json(tmp_path):
    payload = tmp_path / "payload.json"
    payload.write_text('{"topic": "example"}', encoding="utf-8")

    def respond(request):
        assert str(request.url) == "https://example.test/webhook?mode=test"
        assert request.method == "POST"
        assert json.loads(request.content) == {"topic": "example"}
        return httpx.Response(202)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        response = send_alert(client, "https://example.test/webhook?mode=test", payload)

    assert response.status_code == 202


def test_send_alert_raises_on_rejected_webhook(tmp_path):
    payload = tmp_path / "payload.json"
    payload.write_text("{}", encoding="utf-8")
    with (
        httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(429))) as client,
        pytest.raises(httpx.HTTPStatusError) as failure,
    ):
        send_alert(client, "https://example.test/webhook", payload)

    assert failure.value.response.status_code == 429


def test_default_payload_is_available_outside_the_working_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PAYLOAD_FILE_PATH", raising=False)

    assert json.loads(AlertSettings().payload_file_path.read_text(encoding="utf-8"))
