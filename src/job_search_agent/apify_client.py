from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests


class ApifyError(RuntimeError):
    """Raised when Apify returns an unsuccessful response."""


@dataclass(frozen=True)
class ApifyClient:
    token: str
    timeout_seconds: int = 180

    def run_actor_sync(self, actor_id: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
        api_actor_id = actor_id.replace("/", "~")
        url = (
            f"https://api.apify.com/v2/acts/{api_actor_id}/run-sync-get-dataset-items"
            f"?token={self.token}&clean=true&format=json"
        )
        response = requests.post(url, json=payload, timeout=self.timeout_seconds)
        if response.status_code >= 400:
            raise ApifyError(
                f"Apify actor {actor_id} failed with HTTP {response.status_code}: {response.text[:500]}"
            )
        data = response.json()
        if not isinstance(data, list):
            raise ApifyError(f"Apify actor {actor_id} returned non-list dataset output")
        return [item for item in data if isinstance(item, dict)]
