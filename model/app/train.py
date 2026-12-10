"""Train Random Forest vs Logistic Regression on Elliptic. Split by time step (not random), report Recall, Precision, F1."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from txcommon import env

from app.data import FEATURE_NAMES, load_labelled
from app.models import ModelRegistry, RiskModel

SEED = 42
LAST_TRAIN_STEP = 34  # steps 1-34 train, 35-49 test (the Elliptic paper split)


@dataclass(frozen=True)
class ModelSpec:
    version: str
    description: str
    build: Callable[[], object]


MODEL_SPECS = [
    ModelSpec("v1-logistic-regression", "Standardised Logistic Regression (balanced classes), baseline",
              lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", random_state=SEED))),
    ModelSpec("v2-random-forest", "Random Forest, 200 trees (balanced classes)",
              lambda: RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample", n_jobs=-1, random_state=SEED)),
]


def evaluate(y_true, score, threshold=0.5):
    pred = (score >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {"recall": round(float(recall_score(y_true, pred)), 4), "precision": round(float(precision_score(y_true, pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y_true, pred)), 4), "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
            "n_test": int(len(y_true)), "illicit_in_test": int(y_true.sum())}


def importances_of(estimator, n):
    final = estimator[-1] if hasattr(estimator, "steps") else estimator
    raw = getattr(final, "feature_importances_", None)
    if raw is None:
        raw = np.abs(final.coef_[0])
    return raw / raw.sum() if raw.sum() else np.full(n, 1 / n)


def main(force=False, registry=None, specs=MODEL_SPECS, raw_dir=None, max_rows=0):
    registry = registry or ModelRegistry()
    todo = [s for s in specs if force or not registry.exists(s.version)]
    if not todo:
        print("[train] all model versions already in registry, skipping (use --force to retrain)")
        return
    _, timestep, y, X = load_labelled(raw_dir or env("RAW_DIR", "data/raw/elliptic"), max_rows)
    train, test = timestep <= LAST_TRAIN_STEP, timestep > LAST_TRAIN_STEP
    mean, std = X[train].mean(axis=0), X[train].std(axis=0) + 1e-6
    common = {"trained_at": datetime.now(timezone.utc).isoformat(), "sklearn_version": sklearn.__version__,
              "split": {"train_steps": f"1-{LAST_TRAIN_STEP}", "test_steps": f"{LAST_TRAIN_STEP + 1}-49",
                        "n_train": int(train.sum()), "n_test": int(test.sum()), "seed": SEED}}
    for spec in todo:
        estimator = spec.build().fit(X[train], y[train])
        model = RiskModel(estimator, FEATURE_NAMES, mean, std, importances_of(estimator, X.shape[1]))
        metrics = evaluate(y[test], model.predict_proba(X[test]))
        meta = registry.save(spec.version, model, {**common, "description": spec.description, "metrics": metrics})
        print(f"[train] {spec.version}: {meta['metrics']}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--max-rows", type=int, default=0)
    args = parser.parse_args()
    main(args.force, max_rows=args.max_rows)
