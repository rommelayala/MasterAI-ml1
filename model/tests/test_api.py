import numpy as np
from fastapi.testclient import TestClient
from sklearn.linear_model import LogisticRegression

from app import main
from app.data import FEATURE_NAMES, N_FEATURES
from app.models import ModelRegistry, RiskModel


def make_registry(tmp_path):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, N_FEATURES)).astype("float32")
    y = (X[:, 0] > 0).astype(int)
    est = LogisticRegression(max_iter=500).fit(X, y)
    model = RiskModel(est, FEATURE_NAMES, X.mean(0), X.std(0) + 1e-6, np.abs(est.coef_[0]) / np.abs(est.coef_[0]).sum())
    reg = ModelRegistry(tmp_path)
    reg.save("v-test", model, {"description": "test", "metrics": {"recall": 1}, "split": {}})
    return reg


def client(tmp_path):
    main.DEFAULT_VERSION = "v-test"
    main.app.dependency_overrides[main.get_service] = lambda: main.ModelService(make_registry(tmp_path))
    return TestClient(main.app)


def test_predict_returns_light_and_reasons(tmp_path):
    c = client(tmp_path)
    row = [3.0] + [0.0] * (N_FEATURES - 1)
    r = c.post("/predict", json={"rows": [row, [-3.0] + [0.0] * (N_FEATURES - 1)]})
    assert r.status_code == 200
    preds = r.json()["predictions"]
    assert preds[0]["light"] == "red" and preds[1]["light"] == "green"
    assert len(preds[0]["reasons"]) == 3


def test_wrong_number_of_variables_is_rejected(tmp_path):
    assert client(tmp_path).post("/predict", json={"rows": [[1.0, 2.0]]}).status_code == 422


def test_unknown_model_is_404(tmp_path):
    r = client(tmp_path).post("/predict", json={"rows": [[0.0] * N_FEATURES], "model_version": "nope"})
    assert r.status_code == 404
