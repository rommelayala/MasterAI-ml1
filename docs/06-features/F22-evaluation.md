# F22 — Evaluation and metric justification

| | |
|---|---|
| **Status** | Planned |
| **Files** | `model/app/train.py` (`evaluate`), `dashboard/app.py` |

## Goal

Justify the metrics for rare illicit cases and measure the models properly (component 5).

## Acceptance criteria

Ordered by impact on the presentation and the rubric:

- [ ] **Threshold slider in the dashboard** (live demo): moving it updates recall, precision, confusion matrix and
      traffic-light counts on the test set.
- [ ] **Cost selector** (cost of a missed illicit transaction vs a false alarm) that recommends a threshold; the cost
      argument comes from F18.
- [ ] **Chart of metrics per time step** with a marker at step 43, showing the dataset shift.
- [ ] PR-AUC and ROC-AUC added to the recall, precision and F1 already reported.
- [ ] Threshold and traffic-light limits (0.30 / 0.70) chosen on validation with a cost argument from F18.
- [ ] Precision of each colour on the test set.
- [ ] Uncertainty: several seeds or bootstrap intervals for random models.

## How it works

Extend `evaluate()` and store the extra metrics in the `metrics` column of `ml.experiments`; the dashboard shows them.

## Limits and risks

- Changing the traffic-light limits changes the dashboard counts and the README.
- Accuracy stays out of the report except to explain why.

## Tests

Unit test of the metric functions with a tiny hand-made example.
