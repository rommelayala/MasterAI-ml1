# Roadmap

## Project proposal

**Problem.** An auditor of crypto operations has to review thousands of transactions and cannot check them all. We train
models that find the operations that look suspicious, so the auditor reviews those first. The model sets the priority;
the auditor makes the decision.

**Data.** The Elliptic Bitcoin dataset (public, MIT licence). It has 203,769 transactions. Of these, 46,564 have a label
(4,545 illicit and 42,019 licit) and 157,205 have none. There are 165 anonymous variables and 49 time steps. The labels
mark illicit activity, such as scams and ransomware, so we do not claim to detect tax fraud.

**What we will do.**

- Analyse the data: variables, distributions, missing values and bias.
- Prepare it without data leakage, using a split by time step (train, validation, test), not a random one.
- Train at least three models, including a baseline. Two exist (logistic regression and random forest); the third is
  missing.
- Measure with metrics that suit rare fraud: recall, precision, PR-AUC and results per time step. Accuracy is not
  enough, because about 90 % of the labelled data is licit.
- Explain which variables drive the predictions, and write a chapter on ethics and limits.
- Build a small dashboard for the live demo, with a threshold that can be changed to show its effect on recall and
  precision.

## Deadlines

Part I (problem, dataset, first model): 3-10 December 2026. Final report and public presentation: date not given.

## Plan

Each feature page in `06-features/` holds the goal and the acceptance criteria. Write the page before the code. Status:
`Planned`, `In progress`, `Done`, `Dropped`.

The brief gives no weight per component, so the order follows what it requires, what is missing and the effort. When two
tasks compete, do the one with more impact on the rubric first.

| Priority | Feature | Component | Status |
|---|---|---|---|
| Done | [F05](06-features/F05-dashboard.md) Dashboard: comparison, traffic light, riskiest transactions, history | Demo | Done |
| P1 | [F19](06-features/F19-dataset-analysis.md) Dataset analysis | 2 | Planned |
| P1 | [F20](06-features/F20-leakage-safe-preprocessing.md) Validation split without leakage | 3 | Planned |
| P1 | [F21](06-features/F21-third-model.md) Third model and a trivial baseline | 4 | Planned |
| P1 | [F22](06-features/F22-evaluation.md) Evaluation: threshold slider, per time step, PR-AUC | 5 | Planned |
| P2 | [F24](06-features/F24-ethics-and-limitations.md) Ethics and limits | 7 | Planned |
| P2 | [F23](06-features/F23-interpretation.md) Interpretation | 6 | Planned |
| P2 | [F18](06-features/F18-problem-statement.md) Problem statement | 1 | Planned |
| P2 | [F25](06-features/F25-report-and-presentation.md) Report and presentation | Deliverables | Planned |

Out of scope: a second dataset or live data (mempool.space), SMOTE, a model API, medallion layers. The infrastructure
work lives in `infra1`.

## Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-10 | This repository focuses on model training; `infra1` on infrastructure | The two briefs grade different things (data science vs data engineering) |
| 2026-12-10 | Problem: suspicious operations reviewed by an auditor. Not "tax fraud" | Elliptic labels illicit activity and cannot test tax patterns |
| 2026-12-10 | Simplified code: `db` + `trainer` + `dashboard`. Removed pipeline, API, mempool and medallion layers | The ML brief does not grade them; the full version is in `infra1` and in git history |
| 2026-12-10 | Keep Docker with a persisted database | The history of experiments and the demo do not depend on training live |
| 2026-12-10 | Elliptic stays as the dataset | Real, public, labelled, with time structure |
| 2026-12-04 | Elliptic instead of synthetic data | The tax-fraud data does not exist publicly |
| 2026-12-03 | Split by time step, not at random | Avoid mixing future and past |
| 2026-12-03 | Traffic-light limits 0.30 / 0.70 (initial) | Simple start; tune in F22 |
