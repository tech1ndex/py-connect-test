import httpx
from loguru import logger

from py_connect_test.services.webhook import send_alert
from py_connect_test.settings import AlertSettings, HttpSettings


def probe(client: httpx.Client, url: str) -> httpx.Response:
    response = client.get(url, follow_redirects=True)
    response.raise_for_status()
    return response


class HttpTest:
    """Compatibility interface used by the CLI and the MiniRack CronJob."""

    def __init__(self, insecure: bool) -> None:
        self.http_settings = HttpSettings()
        self.alert_settings = AlertSettings()
        self.insecure = insecure

    def get(self) -> httpx.Response | None:
        try:
            with httpx.Client(verify=not self.insecure) as client:
                return probe(client, self.http_settings.url)
        except httpx.RequestError as error:
            logger.error("Connectivity request failed ({})", type(error).__name__)
            return None

    def get_status_code(self) -> int | None:
        response = self.get()
        return response.status_code if response is not None else None

    def post_alerts(self) -> httpx.Response:
        with httpx.Client(verify=not self.insecure) as client:
            return send_alert(client, self.alert_settings.webhook_url, self.alert_settings.payload_file_path)
