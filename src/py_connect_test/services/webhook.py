import json
from pathlib import Path

import httpx


def send_alert(client: httpx.Client, url: str, payload_path: Path) -> httpx.Response:
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    response = client.post(url, json=payload)
    response.raise_for_status()
    return response
