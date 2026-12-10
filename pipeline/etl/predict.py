import logging

log = logging.getLogger(__name__)


class ApiScorer:
    def __init__(self, http, base_url, model_version, batch_size):
        self.http, self.url = http, f"{base_url}/predict"
        self.model_version, self.batch_size = model_version, batch_size

    def score(self, pending):
        """pending: list of (tx_id, features). Returns gold rows."""
        results = []
        for i in range(0, len(pending), self.batch_size):
            batch = pending[i:i + self.batch_size]
            response = self.http.post_json(self.url, {"rows": [list(f) for _, f in batch],
                                                       "model_version": self.model_version, "explain": True})
            for (tx_id, _), pred in zip(batch, response["predictions"], strict=True):
                results.append({"tx_id": tx_id, "model_version": response["model_version"], "score": pred["score"],
                                "light": pred["light"], "reasons": pred["reasons"]})
            log.info("scored %d/%d", min(i + self.batch_size, len(pending)), len(pending))
        return results
