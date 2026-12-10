# ML final project: requirements matrix

Where the project stands against the [ML brief](ml-final-project-brief.md). Reviewed on 2026-12-10 by reading the code and docs; nothing was changed in the code for this review.

**Status values:** `Covered` · `Partial` · `Missing`. A row only becomes `Covered` when the evidence exists in the repo (code, numbers or a written page), not when it is planned.

## Summary

The project was built for the ETL brief, so the **engineering is strong** (pipeline, API, versioning, dashboard) and the **ML study is thin**: two models, no dataset analysis, no ethics section, interpretation limited to a global importance. The work ahead is mostly analysis, evaluation and writing, not new infrastructure.

| # | Component | Status | Evidence today | Gap | Planned feature |
|---|---|---|---|---|---|
| 1 | Problem and relevance | Partial | README intro and traffic-light idea | Written for a tax/crypto-operations audience; needs a short, ML-report version: who is harmed, why detection matters, why recall vs precision matters here | F18 |
| 2 | Dataset analysis | Missing | `docs/02-data.md` and the dataset card describe files and labels; `notebooks/explore_data.ipynb` only shows `head()` | No distributions, no missing-value check, no per-time-step class balance, no bias discussion, no feature-group analysis (93 local vs 72 aggregated) | F19 |
| 3 | Preprocessing without leakage | Partial | Split by time step (1-34 train, 35-49 test); `StandardScaler` is inside the pipeline and fitted on train only; reasons statistics (`mean`, `std`) come from train only | No validation set: any tuning of threshold or hyper-parameters would use the test set. Duplicated cleaning rules in `model/app/data.py` and `pipeline/etl/transform.py`. Nothing documents the leakage checks | F20 |
| 4 | At least 3 models with a baseline | Partial | `v1` logistic regression (baseline) and `v2` random forest | **Only 2 models.** The brief asks for at least 3. A trivial baseline (always "licit") is not reported. No tuning, no cross-validation by time | F21 |
| 5 | Evaluation and metric justification | Partial | Recall, precision, F1, confusion matrix at threshold 0.5; README explains why not accuracy | Threshold-free metrics missing (PR-AUC, ROC-AUC); no per-time-step curve, even though the README says the model degrades after step 43; threshold 0.5 and traffic-light limits (0.30/0.70) are not chosen with a validation set; no cost argument (cost of a missed illicit vs a false alarm) | F22 |
| 6 | Interpretation and limitations | Partial | Global importance from the model; "reasons" = importance x z-score; known limits listed in README | Importance of a logistic regression (|coef|) and of a random forest (impurity) are not comparable and impurity importance is biased; variables are anonymous so interpretation is limited; no permutation importance, no SHAP; reasons are not shown in the dashboard (kept for the next delivery) | F23 |
| 7 | Ethics and limitations | Missing | One line on GDPR; "What breaks" section in README | No section on privacy, bias, and the risk of acting on a score (blocking or reporting a real person). The brief frames this around clinical decisions; here the equivalent is decisions about accounts and people | F24 |

## Deliverables and rules

| Item | Status | Note |
|---|---|---|
| Working product | Covered | Docker Compose, 5 services, dashboard |
| Written report | Missing | Skeleton and per-section plan: [docs/08-ml-report/report-outline.md](../08-ml-report/report-outline.md) |
| Public presentation | Missing | Not started. Rubric: communication, results explanation, answers to questions |
| Part I (3-10 Dec): problem, dataset, first model | Partial | A working baseline and a random forest exist. The "explore a suitable dataset" part is the weak one (component 2) |
| Group rule: everyone understands all the code and has it running | Not applicable until the group is known | If this is a group project, every member needs the quick start from the [README](../../README.md) working locally |

The ETL brief has its own dates (presentation 16/12, delivery 18/12) and criteria. See the [comparison of both briefs](etl-vs-ml-brief-comparison.md).

## Open questions for the professor

1. **Final dates** for the report and the presentation (the PDF only gives Part I).
2. **Dataset domain.** The brief mentions healthcare and lists Catalan open-data portals as suggestions, but says any dataset is valid. Is a non-health, non-Catalan dataset (Elliptic, financial crime) acceptable? We assume yes, because the text says *free to choose*.
3. **Is it graded individually or per group?** The README author line lists one person; `docs/README-apps-proposal.md` lists a team of four roles.
4. **Do the ETL brief and this one share one delivery?** We assume two deliveries from one repository, with the ML report as a separate document.

## How we work from here

One component at a time, documentation first. For each planned feature (F18-F24): write its page in `docs/06-features/` from the template, agree the acceptance criteria, then change code only if the page says so. See the [roadmap](../05-roadmap.md).
