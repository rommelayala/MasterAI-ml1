# F04 — Evaluation: Recall, Precision, F1, confusion matrix

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `model/app/train.py` (`evaluate`), `model/registry/*/metadata.json`, `dashboard/app.py` |
| **Version** | v0.1 |

## Goal
Measure each model on data it has never seen, with metrics that make sense when illicit cases are rare.

## Acceptance criteria
- [x] Evaluation on time steps 35-49 only.
- [x] Recall, Precision and F1 reported. Accuracy is not used.
- [x] Confusion matrix counts saved.
- [x] Metrics visible in the dashboard.

## How it works
`evaluate()` applies a threshold of 0.5 to the score and computes the metrics. The result is stored in `metadata.json`, served by `GET /models` and shown in the dashboard.

## How to use it
Open the dashboard, choose a model version and read "Model quality".

## Result
Test set: 16,670 transactions, 1,083 illicit.

| Version | Recall | Precision | F1 | TP | FP | FN | TN |
|---|---|---|---|---|---|---|---|
| `v1-logistic-regression` | 0.88 | 0.18 | 0.30 | 950 | 4,233 | 133 | 11,354 |
| `v2-random-forest` | 0.69 | 0.99 | 0.81 | 751 | 10 | 332 | 15,577 |

The logistic regression finds more illicit cases but raises many false alarms. The random forest almost never raises a false alarm but misses about one third of the illicit cases.

## Limits and risks
- A single threshold (0.5) is used for the metrics, while the traffic light uses 0.30 and 0.70.
- One split only: no cross-validation.
- Elliptic degrades after time step 43 (dataset shift).

## Tests
No automatic test. The numbers can be reproduced with `--force` retraining (same seed).
