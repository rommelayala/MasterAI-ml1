# F06 — Explainable reason for each result

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `model/app/models.py` (`RiskModel.reasons`), `model/app/main.py` |
| **Version** | v0.1 |

## Goal
Show, with each score, which variables pushed it up, so an analyst knows where to look.

## Acceptance criteria
- [x] Each prediction can return 3 reasons.
- [x] Each reason has the variable name, its z-score and its global importance.
- [x] Reasons are stored in the gold layer.
- [ ] Reasons are shown in the dashboard (planned for the next delivery, branch `next_delivery`).

## How it works
For each transaction, per variable: `|value − mean| / std` (how unusual it is) × the model's global importance of that variable. The 3 highest are returned. Importance is `feature_importances_` for the random forest and the absolute coefficient for the logistic regression, both normalised to sum 1. Mean and standard deviation come from the training steps.

## How to use it
`POST /predict` returns reasons when `explain` is true (default). The pipeline always asks for them. The dashboard does not show them in this delivery.

## Result
Format of one reason (illustrative values): `{"variable": "f53", "z_score": 6.1, "importance": 0.04}`.

## Limits and risks
- It is a simple heuristic, not SHAP: it ignores the direction of the effect and interactions between variables.
- Variables are anonymous, so reasons are technical, not business patterns.

## Tests
`model/tests/test_api.py` checks the API response contract.
