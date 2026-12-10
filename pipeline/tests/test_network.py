import json

import requests

from etl.http import RetryingHttpClient
from etl.network import collect_blocks, fetch_pages, transform_blocks
from etl.run import Pipeline
from test_pipeline import FakeRepo, make


def block(height, **extra):
    return {"id": f"hash{height}", "height": height, "timestamp": 1_700_000_000 + height, "tx_count": 100 + height,
            "size": 1_000_000, "weight": 3_990_000, "extras": {"medianFee": 2.5}, **extra}


class FakeBlocksApi:
    """Serves 3 blocks per page, newest first, like the real API but smaller."""

    def __init__(self, newest=10):
        self.newest, self.urls = newest, []

    def get_json(self, url, params=None):
        self.urls.append(url)
        start = int(url.rsplit("/", 1)[1]) if url.rsplit("/", 1)[1].isdigit() else self.newest
        return [block(h) for h in range(start, max(start - 3, -1), -1)]


def test_fetch_pages_walks_down_the_chain():
    api = FakeBlocksApi(newest=10)
    pages = fetch_pages(api, "http://api", 3)
    assert [[b["height"] for b in p] for p in pages] == [[10, 9, 8], [7, 6, 5], [4, 3, 2]]
    assert api.urls == ["http://api/v1/blocks", "http://api/v1/blocks/7", "http://api/v1/blocks/4"]


def test_fetch_pages_stops_at_genesis():
    assert len(fetch_pages(FakeBlocksApi(newest=2), "http://api", 5)) == 1


def test_transform_drops_duplicates_and_invalid_blocks():
    broken = block(5)
    del broken["tx_count"]
    rows, stats = transform_blocks([[block(7), block(6), broken], [block(6), block(4)]])
    assert [r["height"] for r in rows] == [7, 6, 4]
    assert stats == {"blocks_received": 5, "duplicate_dropped": 1, "invalid_dropped": 1, "kept": 3}
    assert rows[0]["median_fee_sat_vb"] == 2.5 and rows[0]["block_time"].tzinfo is not None


def test_collect_blocks_keeps_the_raw_response_in_bronze(tmp_path):
    rows, stats = collect_blocks(FakeBlocksApi(10), "http://api", 2, tmp_path, "RUN")
    files = sorted((tmp_path / "network" / "RUN").glob("*.json"))
    assert len(files) == 2 and stats["pages"] == 2 and len(rows) == 6
    assert json.loads(files[0].read_text())[0]["id"] == "hash10"  # untouched


def test_get_json_retries_then_succeeds(monkeypatch):
    calls = {"n": 0}

    class Response:
        def raise_for_status(self): pass
        def json(self): return {"ok": True}

    def flaky(method, url, **kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            raise requests.ConnectionError("down")
        return Response()

    monkeypatch.setattr(requests, "request", flaky)
    monkeypatch.setattr("etl.http.time.sleep", lambda s: None)
    assert RetryingHttpClient(retries=4).get_json("http://x") == {"ok": True} and calls["n"] == 3


def test_get_json_gives_up_after_the_last_retry(monkeypatch):
    monkeypatch.setattr(requests, "request", lambda *a, **k: (_ for _ in ()).throw(requests.ConnectionError("down")))
    monkeypatch.setattr("etl.http.time.sleep", lambda s: None)
    try:
        RetryingHttpClient(retries=2).get_json("http://x")
        assert False
    except requests.ConnectionError:
        pass


class RepoWithBlocks(FakeRepo):
    def save_blocks(self, rows, run_id): return len(rows)


def test_run_saves_blocks_from_the_second_source():
    pipeline = make(RepoWithBlocks())
    pipeline.network_stage = lambda run_id: ([{"height": 1}, {"height": 2}], {"kept": 2})
    _, stats = pipeline.run()
    assert stats["network_blocks_inserted"] == 2 and "network_error" not in stats


def test_api_outage_is_recorded_and_the_elliptic_flow_continues():
    def down(run_id): raise requests.ConnectionError("api down")
    repo = RepoWithBlocks()
    pipeline = make(repo)
    pipeline.network_stage = down
    _, stats = pipeline.run()
    assert "api down" in stats["network_error"] and stats["gold_inserted"] == 3 and repo.calls[-1][1] == "success"
