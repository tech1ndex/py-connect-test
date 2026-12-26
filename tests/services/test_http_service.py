import httpx
import pytest

from py_connect_test.services.http import HttpTest, probe


def test_probe_follows_redirect_and_preserves_query():
    def respond(request):
        if request.url.path == "/start":
            assert request.url.params["check"] == "ready"
            return httpx.Response(302, headers={"Location": "/ready"})
        assert request.url.path == "/ready"
        return httpx.Response(204)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        response = probe(client, "https://example.test/start?check=ready")

    assert response.status_code == 204
    assert len(response.history) == 1


def test_probe_rejects_http_error():
    with (
        httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(503))) as client,
        pytest.raises(httpx.HTTPStatusError) as failure,
    ):
        probe(client, "https://example.test")

    assert failure.value.response.status_code == 503


@pytest.mark.parametrize("insecure", [False, True])
def test_legacy_probe_honors_settings_and_tls(monkeypatch, insecure):
    monkeypatch.setenv("PY_CONNECT_TEST_URL", "https://example.test/ready")

    def respond(request):
        assert str(request.url) == "https://example.test/ready"
        return httpx.Response(204)

    client = httpx.Client(transport=httpx.MockTransport(respond))

    def client_factory(*, verify):
        assert verify is not insecure
        return client

    monkeypatch.setattr("py_connect_test.services.http.httpx.Client", client_factory)

    assert HttpTest(insecure=insecure).get_status_code() == 204


def test_legacy_probe_returns_none_on_connection_failure(monkeypatch):
    def respond(request):
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.Client(transport=httpx.MockTransport(respond))
    monkeypatch.setattr("py_connect_test.services.http.httpx.Client", lambda **_: client)

    assert HttpTest(insecure=False).get_status_code() is None
