from etl.predict import ApiScorer
from etl.run import Pipeline


class FakeRepo:
    def __init__(self):
        self.calls = []

    def start_run(self, run_id): self.calls.append(("start", run_id))
    def finish_run(self, run_id, status, stats): self.calls.append(("finish", status, stats))
    def save_silver(self, rows, run_id): return len(rows)
    def pending_for_scoring(self, version): return [(1, [0.0]), (2, [1.0]), (3, [2.0])]
    def save_gold(self, rows, run_id): return len(rows)
    def rollback(self): self.calls.append(("rollback",))


class FakeHttp:
    def post_json(self, url, payload):
        return {"model_version": payload["model_version"],
                "predictions": [{"score": 0.9, "light": "red", "reasons": []} for _ in payload["rows"]]}


class S:
    raw_dir, max_rows, model_version = "x", 0, "v-test"


def make(repo, scorer_http=None, transform_fn=None):
    scorer = ApiScorer(scorer_http or FakeHttp(), "http://api", "v-test", 2)
    return Pipeline(S(), repo, scorer, run_id_factory=lambda: "RUN", extract=lambda d: {},
                    transform_fn=transform_fn or (lambda d, m: ([{"tx_id": 1}], {"kept": 1})))


def test_successful_run_scores_in_batches():
    repo = FakeRepo()
    run_id, stats = make(repo).run()
    assert run_id == "RUN" and stats["gold_inserted"] == 3 and repo.calls[-1][1] == "success"


def test_failed_run_is_recorded_and_reraised():
    repo = FakeRepo()
    def boom(d, m): raise RuntimeError("bad csv")
    try:
        make(repo, transform_fn=boom).run()
        assert False
    except RuntimeError:
        pass
    assert repo.calls[-1][1] == "failed" and ("rollback",) in repo.calls
