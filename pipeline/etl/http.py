import logging
import time

import requests

log = logging.getLogger(__name__)


class RetryingHttpClient:
    """HTTP calls that retry with exponential backoff (2s, 4s, 8s...) before giving up."""

    def __init__(self, retries=5, backoff=2.0, timeout=120):
        self.retries, self.backoff, self.timeout = retries, backoff, timeout

    def _request(self, method, url, **kwargs):
        for attempt in range(1, self.retries + 1):
            try:
                response = requests.request(method, url, timeout=self.timeout, **kwargs)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as exc:
                if attempt == self.retries:
                    raise
                wait = self.backoff ** attempt
                log.warning("%s %s failed (%s), retry %d/%d in %.0fs", method, url, exc, attempt, self.retries, wait)
                time.sleep(wait)

    def post_json(self, url, payload):
        return self._request("POST", url, json=payload)

    def get_json(self, url, params=None):
        return self._request("GET", url, params=params)
