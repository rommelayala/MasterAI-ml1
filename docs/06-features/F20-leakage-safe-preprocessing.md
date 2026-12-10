# F20 — Leakage-safe preprocessing

| | |
|---|---|
| **Status** | Planned |
| **Files** | `model/app/train.py`, `model/app/data.py`, `docs/07-ml-report/report-outline.md` (section 3) |

## Goal

Prepare the data without data leakage and choose thresholds and hyper-parameters without touching the test set
(component 3).

## Acceptance criteria

- [ ] A validation split in time (for example steps 1-24 fit, 25-34 validate, 35-49 final test) documented and
      implemented.
- [ ] Threshold and hyper-parameters chosen on validation only.
- [ ] Written leakage checklist: split before fitting, scaler on train only, no label-derived variables, time order, no
      tuning on test, duplicates across the split.
- [ ] The `split` column of `ml.experiments` records the three splits.

## How it works

Extends the existing temporal split (steps 1-34 train, 35-49 test), which already fits the scaler on train only. The
test set is used once, at the end.

## Limits and risks

- Changing the split changes the numbers in the README: update them.
- Registry files are not versioned in git; retrain to reproduce.

## Tests

Add a test that no row of the validation or test steps appears in training.
