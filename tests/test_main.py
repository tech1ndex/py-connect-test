from unittest.mock import Mock

import httpx
from typer.testing import CliRunner

from py_connect_test.main import app

runner = CliRunner()


def test_cli_only_posts_alert_when_requested(monkeypatch):
    factory = Mock()
    factory.return_value.get_status_code.return_value = 204
    factory.return_value.post_alerts.return_value = httpx.Response(202)
    monkeypatch.setattr("py_connect_test.main.HttpTest", factory)

    assert runner.invoke(app, ["test"]).exit_code == 0
    factory.assert_called_once_with(insecure=False)
    factory.return_value.post_alerts.assert_not_called()

    assert runner.invoke(app, ["test", "-i", "-a"]).exit_code == 0
    assert factory.call_args.kwargs == {"insecure": True}
    factory.return_value.post_alerts.assert_called_once()


def test_cli_fails_on_connection_error_without_posting_alert(monkeypatch):
    factory = Mock()
    factory.return_value.get_status_code.return_value = None
    monkeypatch.setattr("py_connect_test.main.HttpTest", factory)

    assert runner.invoke(app, ["test", "--alerts"]).exit_code == 1
    factory.return_value.post_alerts.assert_not_called()


def test_cli_fails_on_webhook_error(monkeypatch):
    factory = Mock()
    factory.return_value.get_status_code.return_value = 204
    factory.return_value.post_alerts.side_effect = httpx.ConnectError("webhook unavailable")
    monkeypatch.setattr("py_connect_test.main.HttpTest", factory)

    assert runner.invoke(app, ["test", "--alerts"]).exit_code == 1
