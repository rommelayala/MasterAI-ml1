"""Train the models on Elliptic, split by time step (never at random), and report Recall, Precision and F1.

Each run saves the models in the registry folder and, with a database, one experiment per model plus its test scores."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.data import load_labelled

SEED = 42
LAST_TRAIN_STEP = 34  # steps 1-34 train, 35-49 test (the Elliptic paper split)

MODELS = [
    ("v1-logistic-regression", "Standardised logistic regression (balanced classes), baseline",
     lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", random_state=SEED))),
    ("v2-random-forest", "Random forest, 200 trees (balanced classes)",
     lambda: RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample", n_jobs=-1, random_state=SEED)),
]


def evaluate(y_true, score, threshold=0.5):
    pred = (score >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {"recall": round(float(recall_score(y_true, pred)), 4), "precision": round(float(precision_score(y_true, pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y_true, pred)), 4), "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
            "n_test": int(len(y_true)), "illicit_in_test": int(y_true.sum())}


def params_of(model):
    final = model[-1] if hasattr(model, "steps") else model
    return json.loads(json.dumps(final.get_params(), default=str))


def run(raw_dir, registry_dir, conn=None, max_rows=0):
    tx_id, timestep, y, X = load_labelled(raw_dir, max_rows)
    train, test = timestep <= LAST_TRAIN_STEP, timestep > LAST_TRAIN_STEP
    split = {"train_steps": f"1-{LAST_TRAIN_STEP}", "test_steps": f"{LAST_TRAIN_STEP + 1}-49",
             "n_train": int(train.sum()), "n_test": int(test.sum())}
    results = []
    for version, description, build in MODELS:
        model = build().fit(X[train], y[train])
        score = model.predict_proba(X[test])[:, 1]
        metrics = evaluate(y[test], score)
        folder = Path(registry_dir) / version
        folder.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, folder / "model.joblib")
        if conn:
            from app.db import save_experiment
            experiment = {"model_version": version, "description": description, "trained_at": datetime.now(timezone.utc),
                          "sklearn_version": sklearn.__version__, "seed": SEED, "split": split, "params": params_of(model), "metrics": metrics}
            save_experiment(conn, experiment, zip(tx_id[test].tolist(), timestep[test].tolist(), y[test].tolist(), score.tolist()))
        print(f"[train] {version}: {metrics}", flush=True)
        results.append((version, metrics))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-rows", type=int, default=0, help="use only the first N labelled rows (quick test)")
    parser.add_argument("--no-db", action="store_true", help="train and save the models without writing to the database")
    args = parser.parse_args()
    connection = None
    if not args.no_db:
        from app.db import connect
        connection = connect()
    run(os.environ.get("RAW_DIR", "data/raw/elliptic"), os.environ.get("REGISTRY_DIR", "registry"), connection, args.max_rows)
