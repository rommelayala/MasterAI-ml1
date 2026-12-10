# F23 — Interpretation of the models

| | |
|---|---|
| **Status** | Planned |
| **Files** | new notebook `notebooks/03_interpretation.ipynb` |

## Goal

Explain which variables influence the predictions and discuss the limits (component 6).

## Acceptance criteria

- [ ] Permutation importance on the test set for every model, on one comparable scale.
- [ ] SHAP (or equivalent) for the best model: global summary plus three cases (true positive, false negative, false
      positive).
- [ ] **Case view in the dashboard:** the three cases (true positive, false negative, false positive) with the variables
      that weighed most, for the live explanation to the class.
- [ ] Group-level reading: local vs aggregated variables.
- [ ] Limits written plainly: anonymous variables, temporal shift, 23 % labelled, one network and period.
- [ ] Decision on whether the dashboard shows the reasons (today kept for the next delivery).

## How it works

A notebook that loads the models from `model/registry/` and the test split. Impurity importance of the random forest is
biased and logistic coefficients use another scale, so they are not compared directly.

## Limits and risks

- SHAP on 16,670 rows can be slow: sample if needed and say so.
- Anonymous variables limit what can be said to users.

## Tests

Re-run the notebook; compare two seeds for stability.
