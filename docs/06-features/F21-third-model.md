# F21 — Third model and trivial baseline

| | |
|---|---|
| **Status** | Planned |
| **Files** | `model/app/train.py` |

## Goal

Train and compare at least three models including a baseline (component 4). Today there are two.

## Acceptance criteria

- [ ] A third model added to `MODELS`, for example gradient boosting (`HistGradientBoostingClassifier`); the choice is
      justified in the page.
- [ ] A trivial baseline (always licit) reported to show what accuracy hides.
- [ ] Hyper-parameter search on validation with the search space written down.
- [ ] All models use the same split, seed and metrics; one comparison table.
- [ ] **Experiment history stored in the database:** each training run saves model, parameters, split, seed and metrics,
      and the dashboard compares all models from it without retraining (the demo must not depend on training live).
- [ ] The dashboard lists the new version without code changes.

## How it works

A new entry in `MODELS` in `train.py`. The database and the dashboard already handle any number of versions.

## Limits and risks

- More models mean longer training in the `trainer` container.
- SMOTE (F13) is a candidate variant, not a new model.

## Tests

Training smoke test on a few hundred rows (`--max-rows`).
