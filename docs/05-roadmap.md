# Roadmap and Feature Log

This is the living record of what we build. **Rule:** a feature is not "Done" until its documentation page is written.

## How we work
1. Add the feature to the table below with status `Planned`.
2. Copy [`06-features/_template.md`](06-features/_template.md) to `06-features/<id>-<name>.md` and fill in the goal and acceptance criteria **before** coding.
3. Build it. Set the status to `In progress`.
4. When it works, complete the feature page (how to use it, result, limits) and set `Done`.
5. Update the [user guide](04-user-guide.md) if the user sees something new.

**Status values:** `Planned` · `In progress` · `Done` · `Dropped`

## Deadlines
| Date | Deliverable |
|---|---|
| Mon 7/12/26, 22:00 | Proposal (PDF, 1-2 pages) + private GitHub repo link |
| Sun 31/1/27, 22:00 | AI Product Brief, slides, backup video, prototype v1.0 (deployed) |
| Mon 1/2/27, 18:00 | End of the hotfix window |

## Focus of this repository: model training

This repository is the **Machine Learning final project**. Its focus is training, comparing and understanding models that identify suspicious operations (Lintern Cripto Operations topic). Training is only one of the seven graded components (problem, dataset analysis, leakage-safe preprocessing, three models, metrics, interpretation, ethics), so the roadmap covers the whole study, not just the fit. Infrastructure work (containers, persistence, versioning, release) belongs to the sister repository `infra1` and is not planned here. The dashboard is kept as the live demo for the presentation.

**Priority order:** F19 dataset analysis, then F20 leakage-safe split, F21 third model, F22 evaluation, F23 interpretation, F24 ethics, F25 report and presentation. Features F01-F06 and F17 below were built for the ETL delivery and are **inherited**: they are kept working but not extended.

## ML final project (second brief)

Added on 2026-12-10. The [ML brief](00-assignment/ml-final-project-brief.md) asks for seven report components; the gap analysis is in the [requirements matrix](00-assignment/ml-requirements-matrix.md) and the report skeleton in [08-ml-report/report-outline.md](08-ml-report/report-outline.md). Order of work: documentation first, then one feature at a time. Write the feature page **before** touching code.

| Deadline | Deliverable |
|---|---|
| 3-10 Dec 2026 (Part I) | Problem, dataset exploration, first working model. Baseline exists; dataset analysis (F19) is the weak part |
| To confirm | Final report and public presentation (no date in the PDF) |

| ID | Feature | Brief component | Status | Doc |
|---|---|---|---|---|
| F18 | Problem statement and relevance for the report | 1 | Planned | |
| F19 | Dataset analysis notebook: variables, distributions, missing values, class balance per time step, biases | 2 | Planned | |
| F20 | Leakage-safe preprocessing: validation split, leakage checklist, single cleaning rule | 3 | Planned | |
| F21 | Third model (and a trivial baseline), tuning on validation, same-split comparison | 4 | Planned | |
| F22 | Evaluation: PR-AUC, ROC-AUC, metrics per time step, threshold and traffic-light limits chosen on validation, cost argument | 5 | Planned | |
| F23 | Interpretation: permutation importance for all models, SHAP for the best, three case studies | 6 | Planned | |
| F24 | Ethics and limitations chapter: privacy, bias, risk of acting on a score, GDPR and AI Act | 7 | Planned | |
| F25 | Written report (PDF) and presentation, with the dashboard as the live demo of the model comparison | Deliverables | Planned | [outline](08-ml-report/report-outline.md) |

F13 (SMOTE) and F15 (LLM explanations) stay in "Next versions"; F13 can be reused as a candidate for F21.

## MVP (v0.1)
| ID | Feature | Owner | Status | Doc |
|---|---|---|---|---|
| F01 | Load and prepare the Elliptic data (labelled rows, time split) | Technical | Done | [F01](06-features/F01-elliptic-data.md) |
| F02 | Model input variables from Elliptic | Technical | Done | [F02](06-features/F02-model-variables.md) |
| F03 | Model training: Random Forest vs Logistic Regression | Technical | Done | [F03](06-features/F03-model-training.md) |
| F04 | Evaluation: Recall, Precision, F1, confusion matrix | Technical | Done | [F04](06-features/F04-evaluation.md) |
| F05 | Streamlit app: traffic light and network activity | Technical | Done | [F05](06-features/F05-dashboard.md) |
| F06 | Explainable reason for each result (stored in gold; dashboard display planned for the next delivery) | Technical | In progress | [F06](06-features/F06-explanations.md) |
| F17 | Second source: Bitcoin network API (mempool.space), retries and pagination | Technical | Done | [F17](06-features/F17-bitcoin-network-source.md) |
| F07 | Wash trading pattern | Technical | Planned | |
| F08 | Unjustified sales pattern | Technical | Planned | |
| F09 | Bias and failure check (users with few operations) | Design & Resp. AI | Planned | |
| F10 | User test with 3-5 people, one iteration documented | Design & Resp. AI | Planned | |
| F11 | Public deployment | Technical | Planned | |
| F12 | README "What breaks" section | All | Planned | |

**Note (2026-12-08):** F01 to F06 are built, tested by hand or by automatic tests, and documented. F07 and F08 are not possible with Elliptic (see below).

## Next versions
| ID | Feature | Version | Status |
|---|---|---|---|
| F13 | Variable importance and SMOTE (class balancing) | v0.2 | Planned |
| F14 | External validation with a second dataset (Elliptic is now the main one) | v0.3 | Planned |
| F15 | LLM writes the explanation in plain language | v0.4 | Planned |
| F16 | More patterns: mixers, unreported exchanges | v1.0 | Planned |

**Architecture:** see the [flow diagram](07-technical-docs/01-flow-diagram.md) and the [sequence diagram](07-technical-docs/02-sequence-diagram.md). The roadmap tracks what to build; the diagrams explain how it works.

## Data sources
| Source | Use | Status |
|---|---|---|
| Elliptic Data Set (`data/raw/elliptic/`, Hugging Face mirror, MIT) | **Main dataset**: training and testing | Downloaded. Zip stored with Git LFS. See [data docs](02-data.md) |
| BigQuery `crypto_bitcoin` / `crypto_ethereum` | Possible second dataset or tax-pattern data (v0.3+) | Not started |

Elliptic has 166 anonymous variables, so it **cannot** test the three tax patterns (F07, F08 and the splitting idea). Their status is open until we decide whether to keep them with another dataset.

## Decisions log
| Date | Decision | Reason |
|---|---|---|
| 2026-12-03 | Start with the splitting pattern only, end to end | Get something working first, then add patterns |
| 2026-12-03 | Synthetic data first, real distributions later | No public labelled tax-fraud data exists. **Superseded on 2026-12-04** |
| 2026-12-04 | Use the Elliptic dataset as the main data, not synthetic data | It is real, public and labelled; synthetic generator was never built |
| 2026-12-08 | Deliver the project as a dockerized medallion pipeline: 5 containers (db, trainer, model-api, pipeline, dashboard), bronze/silver/gold, two model versions | Meets the AI Infrastructures Project1 brief and reuses this proposal. Diagrams: [flow](07-technical-docs/01-flow-diagram.md), [sequence](07-technical-docs/02-sequence-diagram.md) |
| 2026-12-08 | First delivery limited to the professor's brief; the rest lives in branch `next_delivery` | The professor asked for a defined set of stages; the extras are kept for the next delivery |
| 2026-12-08 | Second source is the Bitcoin network API, and the model is not applied to it | A CSV alone is not valid for Extract. The Elliptic variables cannot be rebuilt from raw transactions, and there are no labels in the API |
| 2026-12-10 | This repository is oriented to model training; `infra1` is oriented to local Docker infrastructure with persisted data | The two briefs grade different things (data science vs data engineering). Splitting the focus keeps each report honest and avoids polishing infrastructure here that does not score |
| 2026-12-10 | Reuse this repository for the ML final project instead of starting a new one | The pipeline, API and model registry already exist; the ML brief needs analysis, a third model, evaluation, interpretation and ethics on top of them |
| 2026-12-10 | Documentation first, code later, one feature at a time (F18-F25) | Agreed with the author. Each feature page is written before coding |
| 2026-12-10 | Keep Elliptic as the dataset for the ML project | The brief allows any dataset; real, public, labelled, with a temporal structure. To confirm with the professor (see matrix, open questions) |
| 2026-12-03 | Traffic light limits 0.30 / 0.70 (initial) | Simple start; tune with Recall and Precision |
| 2026-12-03 | Train/test split of Elliptic by time step, not random | Avoid mixing future and past |
