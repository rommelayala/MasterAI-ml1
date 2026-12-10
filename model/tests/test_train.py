import numpy as np
import pandas as pd
import pytest

from app.data import N_FEATURES, load_labelled
from app.train import LAST_TRAIN_STEP, MODELS, evaluate, run


@pytest.fixture
def raw_dir(tmp_path):
    """A tiny Elliptic-like dataset: 300 labelled rows over steps 1-49, plus 20 unknown rows."""
    rng = np.random.default_rng(0)
    n = 320
    tx = np.arange(1000, 1000 + n)
    step = np.tile(np.arange(1, 50), n // 49 + 1)[:n]
    X = rng.normal(size=(n, N_FEATURES)).astype("float32")
    label = (X[:, 0] > 0.5).astype(int)
    cls = np.where(label == 1, "1", "2").astype(object)
    cls[-20:] = "unknown"
    pd.DataFrame({"txId": tx, "class": cls}).to_csv(tmp_path / "elliptic_txs_classes.csv", index=False)
    pd.concat([pd.DataFrame({0: tx, 1: step}), pd.DataFrame(X, columns=range(2, N_FEATURES + 2))], axis=1).to_csv(
        tmp_path / "elliptic_txs_features.csv", header=False, index=False)
    return tmp_path


def test_unknown_rows_are_dropped_and_labels_mapped(raw_dir):
    tx_id, timestep, y, X = load_labelled(raw_dir)
    assert len(tx_id) == 300 and X.shape == (300, N_FEATURES)
    assert set(y.tolist()) == {0, 1}


def test_evaluate_counts_and_ignores_accuracy():
    y = np.array([1, 1, 0, 0, 0])
    m = evaluate(y, np.array([0.9, 0.2, 0.8, 0.1, 0.1]))
    assert (m["tp"], m["fn"], m["fp"], m["tn"]) == (1, 1, 1, 2)
    assert m["recall"] == 0.5 and m["precision"] == 0.5 and "accuracy" not in m


def test_run_trains_every_model_on_the_past_and_saves_it(raw_dir, tmp_path):
    registry = tmp_path / "registry"
    results = run(raw_dir, registry)
    assert [v for v, _ in results] == [v for v, _, _ in MODELS]
    for version, metrics in results:
        assert (registry / version / "model.joblib").exists()
        assert metrics["n_test"] == int((load_labelled(raw_dir)[1] > LAST_TRAIN_STEP).sum())
