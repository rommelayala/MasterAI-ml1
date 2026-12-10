# Lintern Cripto Operations: detecting suspicious crypto transactions

## Rommel Ayala Monge - Ayala-IQ - AI powered

**Problem.** An auditor of crypto operations has to review thousands of transactions and cannot check them all. We train
models that flag the ones that look suspicious, so the auditor reviews those first. The model sets the priority; the
auditor decides.

**Focus.** This is the Machine Learning final project (La Salle). What counts is the study around the models: data
analysis, a split without leakage, at least three models, metrics for rare fraud, interpretation and ethics. The Docker
app is the support and the live demo. Its sister project, `infra1`, focuses on the infrastructure.

**Data.** [Elliptic Bitcoin dataset](docs/02-data.md): 203,769 transactions, 46,564 labelled (4,545 illicit, 42,019
licit), 165 anonymous variables, 49 time steps. The labels mark illicit activity, not tax fraud.

## Results so far

Trained on time steps 1-34, tested on 35-49 (16,670 transactions, 1,083 illicit), threshold 0.5.

| Model | Recall | Precision | F1 |
|---|---|---|---|
| `v1-logistic-regression` (baseline) | 0.88 | 0.18 | 0.30 |
| `v2-random-forest` | 0.69 | 0.99 | 0.81 |

We do not use accuracy: about 90 % of the labelled data is licit, so "always licit" would score 90 % and find nothing.

## Run it

```bash
git lfs pull && unzip data/raw/elliptic.zip -d data/raw/    # dataset
cp .env.example .env                                         # then change POSTGRES_PASSWORD
docker compose up -d --build db dashboard
docker compose run --rm trainer                              # trains the models, saves results in the database
```

Dashboard: <http://localhost:8502>. Tests: `docker compose run --rm --no-deps --entrypoint "" trainer python -m pytest
-q tests`.
`docker compose down` keeps the data; `docker compose down -v` deletes the database.

| Service | Role |
|---|---|
| `db` | PostgreSQL with a volume. Stores every experiment and the test scores |
| `trainer` | One-off job: trains the models, saves them in `model/registry/` and the results in the database |
| `dashboard` | Streamlit: model comparison, traffic light by time step, riskiest transactions, experiment history |

## Brief status

The [brief](docs/00-main-requirement/ml-final-project-brief.md) asks for seven components. The [roadmap](docs/05-roadmap.md)
maps each one to a feature.

| Component | Status |
|---|---|
| 1 Problem | Agreed, to write in the report |
| 2 Dataset analysis | **To do** (F19) |
| 3 Preprocessing without leakage | Time split done; validation split to do (F20) |
| 4 Three models with a baseline | **Two models**; third to do (F21) |
| 5 Evaluation | Recall, precision, F1 done; PR-AUC, per time step, threshold to do (F22) |
| 6 Interpretation | To do (F23) |
| 7 Ethics and limits | To do (F24) |

## Known limits

- The data is a past period: the models get worse after time step 43 (a dark-market shutdown changed behaviour).
- Only 23 % of the transactions are labelled; unknown rows are dropped, not scored.
- At threshold 0.5 the random forest misses about 31 % of the illicit cases. The traffic-light limits (0.30 and 0.70)
  are initial values.
- The variables are anonymous, so no reason can be given in business terms.
- Local use only: no authentication. Do not expose the ports.

## Docs

- [Brief](docs/00-main-requirement/ml-final-project-brief.md) · [Structure](docs/01-project-structure.md)
- [Data](docs/02-data.md) · [Dataset card](docs/03-elliptic-dataset-card.md) · [User guide](docs/04-user-guide.md)
- [Roadmap](docs/05-roadmap.md) · [Features](docs/06-features/F05-dashboard.md)
- [Report outline](docs/07-ml-report/report-outline.md)

## AI tools used

Claude Code (Anthropic) helped with the code, tests and documentation. All code was run, tested and reviewed by the
author.
