# F03 — Model training: Random Forest vs Logistic Regression

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `model/app/train.py`, `model/app/models.py` |
| **Version** | v0.1 |

## Goal
Train two models on the labelled Elliptic data and keep both, versioned, so they can be compared.

## Acceptance criteria
- [x] Two models: a baseline (logistic regression) and a random forest.
- [x] Split by time step: steps 1-34 train, 35-49 test.
- [x] Classes are balanced with class weights (not SMOTE, which is F13).
- [x] Fixed seed (42), so the result can be repeated.
- [x] Each model is saved with its metrics and metadata.

## How it works
| Version | Model |
|---|---|
| `v1-logistic-regression` | `StandardScaler` + `LogisticRegression` (`class_weight="balanced"`) |
| `v2-random-forest` | `RandomForestClassifier`, 200 trees (`class_weight="balanced_subsample"`) |

`train.py` loads the labelled rows, fits each model on steps 1-34, evaluates on steps 35-49 and saves `model.joblib` plus `metadata.json` in `model/registry/<version>/`. Versions already in the registry are skipped.

## How to use it
The `trainer` service does it on the first `docker compose up`. To retrain:

```bash
docker compose run --rm trainer python -m app.train --force
```

## Result
29,894 rows for training and 16,670 for testing. Metrics are in [F04](F04-evaluation.md).

## Limits and risks
- The trainer reads the CSV directly, not the silver table.
- The models are not tuned: the random forest uses default settings.
- Registry files are not versioned in git, so a retrained model can differ from the one in the README if the library version changes (`metadata.json` stores it).

## Tests
`model/tests/test_api.py` uses the registry to check the API. There is no test of the training itself.
