import logging
import time
from datetime import datetime, timezone

import requests

from etl.config import Settings
from etl.db import PostgresRepository
from etl.extract import bronze_manifest
from etl.http import RetryingHttpClient
from etl.network import collect_blocks
from etl.predict import ApiScorer
from etl.transform import transform

log = logging.getLogger("pipeline")


def new_run_id():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


class Pipeline:
    """bronze (raw CSV) -> silver (labelled, validated) -> model API -> gold (score + traffic light + reasons)."""

    def __init__(self, settings, repository, scorer, run_id_factory=new_run_id, extract=bronze_manifest, transform_fn=transform,
                 network_stage=None):
        self.settings, self.repository, self.scorer = settings, repository, scorer
        self.network_stage = network_stage  # callable(run_id) -> (rows, stats); None = second source off
        self.run_id_factory, self.extract, self.transform = run_id_factory, extract, transform_fn

    def run(self):
        run_id = self.run_id_factory()
        stats = {"model_version": self.settings.model_version}
        self.repository.start_run(run_id)
        t0 = time.perf_counter()
        try:
            stats["bronze"] = self.extract(self.settings.raw_dir)
            self._run_network_stage(run_id, stats)
            rows, stats["transform"] = self.transform(self.settings.raw_dir, self.settings.max_rows)
            stats["silver_inserted"] = self.repository.save_silver(rows, run_id)
            scored = self.scorer.score(self.repository.pending_for_scoring(self.settings.model_version))
            stats["gold_inserted"] = self.repository.save_gold(scored, run_id)
        except Exception as exc:
            self.repository.rollback()
            stats["error"] = repr(exc)
            self.repository.finish_run(run_id, "failed", stats)
            log.exception("run %s failed", run_id)
            raise
        stats["seconds"] = round(time.perf_counter() - t0, 1)
        self.repository.finish_run(run_id, "success", stats)
        log.info("run %s OK: %s", run_id, stats)
        return run_id, stats


    def _run_network_stage(self, run_id, stats):
        """Second source. An outage of the external API is recorded but does not stop the Elliptic flow."""
        if self.network_stage is None:
            return
        try:
            rows, stats["network"] = self.network_stage(run_id)
        except (requests.RequestException, ValueError, KeyError) as exc:
            stats["network_error"] = repr(exc)
            log.warning("network source skipped: %r", exc)
            return
        stats["network_blocks_inserted"] = self.repository.save_blocks(rows, run_id)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = Settings()
    with PostgresRepository(settings.db_dsn) as repository:
        http = RetryingHttpClient()
        scorer = ApiScorer(http, settings.model_api_url, settings.model_version, settings.batch_size)
        network_stage = None
        if settings.network_pages > 0:
            def network_stage(run_id):
                return collect_blocks(http, settings.network_api_url, settings.network_pages, settings.bronze_dir, run_id)
        pipeline = Pipeline(settings, repository, scorer, network_stage=network_stage)
        while True:
            pipeline.run()
            if settings.interval_min <= 0:
                break
            log.info("sleeping %d min until next run", settings.interval_min)
            time.sleep(settings.interval_min * 60)


if __name__ == "__main__":
    main()
