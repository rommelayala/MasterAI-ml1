# Lintern Cripto Operations: training models to detect suspicious crypto transactions
## Rommel Ayala Monge - Ayala-IQ - AI powered

## Focus of this repository: model training

This is the **Machine Learning final project** (La Salle). Its central goal is to **train, compare and understand models that identify suspicious operations** in the Lintern Cripto Operations topic. Training is one of the seven components the brief grades, so the real focus is a **rigorous study around the models**, from the data to the ethics. The work that counts here is data science:

1. understand the data: variables, distributions, missing values, biases;
2. prepare it **without data leakage** (time-based split, validation set, nothing fitted on test);
3. train and compare **at least three models**, with a baseline (today: logistic regression and random forest; a third is missing);
4. evaluate with metrics suited to rare fraud (recall, precision, PR-AUC, per time step) and choose the threshold on validation data;
5. interpret what drives the predictions and state the limits;
6. discuss ethics: privacy, bias and the risk of acting on a score.

The containers, medallion layers and dashboard below are the **supporting product** around the models. They are not graded by this brief, and their engineering is the focus of the sister repository `infra1` (AI Infrastructures Project 1). The dashboard is still useful here as the **live demo** of the presentation (the rubric looks at the professionalism of the visual demo) and to show the model comparison to the class. Plan: [roadmap](docs/05-roadmap.md#focus-of-this-repository-model-training). Brief and gaps: [requirements matrix](docs/00-assignment/ml-requirements-matrix.md). Difference between the two briefs: [comparison](docs/00-assignment/etl-vs-ml-brief-comparison.md).

## The problem and the supporting product

**Problem:** many crypto users and small platforms cannot tell which transactions look suspicious. This project scores 46,564 labelled Bitcoin transactions from the public [Elliptic dataset](docs/02-data.md) and shows each one with a **traffic light (green / yellow / red)**. A second source, the public Bitcoin API of mempool.space, adds the current activity of the network.

The supporting pipeline (inherited from `infra1`):
1. **extracts** from two sources: the Elliptic CSV files (kept untouched in bronze, with their hash) and the mempool.space API (recent Bitcoin blocks, with retries and pagination, raw JSON kept in bronze);
2. **transforms**: drops *unknown* Elliptic rows, duplicates and invalid rows; types and cleans the API blocks (silver);
3. scores every labelled transaction with a versioned model served by FastAPI;
4. **loads** score and traffic light into PostgreSQL (gold);
5. answers the question in a Streamlit dashboard.

```
Elliptic CSV → BRONZE (raw, hashed) → SILVER (labelled, validated) → model-api (FastAPI) → GOLD (score + light) → dashboard
mempool.space API → BRONZE (raw JSON) → SILVER (btc_blocks) ───────────────────────────→ dashboard
```

| Layer | What it holds | Where |
|---|---|---|
| **Bronze** | The original Elliptic files (read-only, size and SHA-256 recorded per run) and the raw JSON answers of the Bitcoin API | `data/raw/elliptic/`, `data/bronze/network/` |
| **Silver** | 46,564 labelled transactions (4,545 illicit), 165 variables each, typed and deduplicated; and the recent Bitcoin blocks | `silver.transactions`, `silver.btc_blocks` |
| **Gold** | Score and traffic light per transaction and model version; view `gold.light_by_timestep` | `gold.transaction_risk` |
| **Ops** | One row per pipeline run: status, counts, hashes, errors | `ops.pipeline_runs` |

## Status against the ML brief

The ML brief ([PDF](docs/00-assignment/Master_ML_Final_project.pdf), [summary](docs/00-assignment/ml-final-project-brief.md)) asks for seven report components: problem, dataset analysis, preprocessing without leakage, **at least three models** including a baseline, justified metrics, interpretation, and ethics. Report outline: [docs/08-ml-report/report-outline.md](docs/08-ml-report/report-outline.md).

Status on 2026-12-10: the baseline and a random forest exist. **Still to do:** dataset analysis, a third model, the validation split, threshold-free metrics, interpretation beyond global importance and the ethics chapter. The documentation was updated first; the code has not been changed for this brief yet.

Deliverables: written report and public presentation. Part I (problem, dataset, first model) was due 3-10 Dec 2026; final dates not given.

## Inherited from the ETL brief (reference only)

The table below belongs to the ETL assignment, whose focus and delivery live in `infra1`. It is kept here as a record of what the supporting pipeline already satisfies.

Source: page 41 ("Project 1") of *AI Infrastructures and Data Management · Introduction to ETL*, file `class2-vitualization-etl.pdf` (study repo: `1-MasterAI/semana/w7/Continguts/ai-infraData/`). In class (25/11/2026) the same slide was shown as slide 49 of the longer deck; the PDF version also lists the **deliverables**. A photo of the slide shown in class is in [docs/00-assignment/project1-brief-slide49.jpg](docs/00-assignment/project1-brief-slide49.jpg). No separate full statement had been received when this was written; clarifications given orally are in the class summary `1-MasterAI/semana/w6/Continguts/ai-infraData/infra-resumen_25-11-26.md` (section 12).

| What the slide asks | Where it is in this project | Status |
|---|---|---|
| **Set the problem** | Problem statement at the top of this page | Done |
| **Extract**: API or different data resources, call the API, retry | Two sources: Elliptic CSV files (`pipeline/etl/extract.py`) and the public mempool.space API with retries and pagination (`pipeline/etl/network.py`, `pipeline/etl/http.py`) | Done |
| **Transform**: remove duplicates, normalise, remove or anonymise the user ID (GDPR) | `pipeline/etl/transform.py`: drops unknown rows, duplicates and invalid rows. The dataset has no personal data (hashed ids). There is no text to normalise | Done, adapted to numeric data |
| **AI model served with FastAPI**, batches, evaluate, model versioning (the slide marks versioning as *not yet*) | `model/app/` (API, training, registry), batches of 500 in `pipeline/etl/predict.py`, Recall/Precision/F1, `v1` and `v2` | Done |
| **Load**: choose and justify the database | PostgreSQL, see [Design decisions](#design-decisions) | Done |
| **Orchestration and dashboard** that answers the problem | `docker-compose.yml` and `dashboard/app.py` (Streamlit) | Done |
| **Also: medallion architecture, versioning** | Bronze, silver and gold; versioned models and `model_version` in gold; git | Done |
| **Deliverable: process documentation** (PDF, screenshots of the process, max 30 pages) | Not written yet. The README, `docs/` and the diagrams are the raw material | **Missing** |
| **Deliverable: code** (GitHub repo and/or ZIP) | This repository | Done once pushed |
| **Deliverable: presentation** | Not prepared yet | **Missing** |
| **One container per person** (oral) | 5 services: `db`, `trainer`, `model-api`, `pipeline`, `dashboard` | Done |

**About the extract step.** In class the professor said that a CSV alone is not valid. That is why the pipeline also calls a public API. The model is **not** applied to the API data: it was trained on the Elliptic variables, which cannot be rebuilt from raw transactions, so the API gives context about the same network instead.

### Beyond the brief (kept for the next delivery)

These parts were not requested for this delivery. They live in the branch **`next_delivery`** (a snapshot of the full project) and are not part of what is presented here:

- Reasons for each score shown in the dashboard (the API and the gold table still compute and store them).
- CSV upload and the 20-row sample download in the dashboard.
- A model trained on, or applied to, the API data (needs labelled data).

## Quick start

```bash
git lfs pull                                   # fetch data/raw/elliptic.zip
unzip data/raw/elliptic.zip -d data/raw/       # creates data/raw/elliptic/
cp .env.example .env                           # change POSTGRES_PASSWORD
docker compose up -d --build db trainer model-api dashboard
docker compose run --rm pipeline               # about 1 minute
```

- Dashboard: http://localhost:8501
- API docs: http://localhost:8000/docs
- Stop everything: `docker compose down` (add `-v` to also delete the database)
- Database created before the Bitcoin API source existed? Apply the new table without losing data: `docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/init.sql`

The `trainer` service trains both models on first start and stores them in `model/registry/`. Use `docker compose run --rm trainer python -m app.train --force` to retrain.

## Services

| Service | Image / build | Role |
|---|---|---|
| `db` | `postgres:16-alpine` | Silver, gold and run history. Schema in `db/init.sql` |
| `trainer` | `model/Dockerfile` | One-shot job: trains the models and writes the registry |
| `model-api` | `model/Dockerfile` | FastAPI: `/health`, `/models`, `/predict` (score, light, reasons) |
| `pipeline` | `pipeline/Dockerfile` | ETL job: bronze → silver → API → gold. Idempotent. `PIPELINE_INTERVAL_MIN` > 0 runs it in a loop |
| `dashboard` | `dashboard/Dockerfile` | Streamlit: model quality, traffic light by time step, top risks, Bitcoin network activity, run history |

Orchestration is Docker Compose with health checks: the API waits for the trainer, the pipeline and dashboard wait for the database and the API.

## The model

Elliptic labels are split **by time step, not at random**: steps 1-34 train, steps 35-49 test, so the model never sees the future. Results on the 16,670 test transactions (1,083 illicit), threshold 0.5:

| Version | Model | Recall | Precision | F1 |
|---|---|---|---|---|
| `v1-logistic-regression` | Standardised Logistic Regression (baseline) | 0.88 | 0.18 | 0.30 |
| `v2-random-forest` (default) | Random Forest, 200 trees | 0.69 | 0.99 | 0.81 |

We report Recall, Precision and F1, **not accuracy**: only about 10 % of labelled transactions are illicit, so a model that says "licit" always would reach about 90 % accuracy and be useless.

- The logistic regression catches more illicit cases but raises many false alarms; the random forest almost never raises a false alarm but misses about one third of the illicit cases. Which one is better depends on the cost of each mistake, so both versions are kept and can be compared in the dashboard.
- **Traffic light:** score below 0.30 is green, 0.30 to 0.70 is yellow (review), 0.70 or more is red. These limits are initial and should be tuned with Recall and Precision.
- **Reasons:** the 3 variables with the highest *global importance x how unusual this value is* for that transaction. Elliptic variables are anonymous (`f1`..`f165`), so reasons cannot be given in business terms.

## Tests

```bash
docker compose run --rm --no-deps --entrypoint "" pipeline python -m pytest -q tests   # 14 tests: cleaning, idempotent run, failure handling, API source, retries
docker compose run --rm --no-deps --entrypoint "" model-api python -m pytest -q tests  # 3 tests: API contract and errors
```

## Design decisions

- **PostgreSQL** for silver and gold: typed columns, keys and a view that the dashboard reads directly. Bronze stays as files because it is the untouched source.
- **Medallion layers:** each step can be re-run and audited on its own; a bug in cleaning never destroys the original data.
- **Versioned models in a registry** (`metadata.json` with metrics, split and library version) and a `model_version` column in gold, so several versions can be compared on the same transactions.
- **Idempotent pipeline:** primary keys plus `ON CONFLICT DO NOTHING` and a "pending for scoring" query mean a second run inserts nothing twice (verified: second run inserts 0 rows).
- **GDPR:** the dataset is public and anonymised (hashed transaction ids, anonymous variables). No personal data is stored or shown.
- **Secrets:** `.env` is not committed; `.env.example` shows the variables.

## What breaks (known limits)

- **Gold includes the training steps.** All labelled transactions are scored, so the traffic light counts look better than they would on new data. Use the test metrics (steps 35-49) to judge quality.
- **Dataset shift:** in Elliptic the model degrades after time step 43 (a dark-market shutdown changed behaviour). A model trained on the past can fail on new patterns.
- **Only 23 % of transactions are labelled** (46,564 of 203,769). *Unknown* rows are dropped, not scored.
- **Random Forest misses about 31 % of illicit cases** at threshold 0.5; lowering the red limit trades precision for recall.
- **No business reasons:** variables are anonymous, so we cannot say "split sales". Tax-specific patterns need another dataset.
- **Local run only:** no authentication on the API or dashboard; do not expose the ports to the internet.

## Data and documentation

- Dataset: Elliptic Bitcoin dataset (public, MIT licence). Raw zip is stored with Git LFS. [Data docs](docs/02-data.md) · [Dataset card](docs/03-elliptic-dataset-card.md)
- Architecture diagrams: [flow, from CSV to dashboard](docs/07-technical-docs/01-flow-diagram.md) · [sequence, who calls whom](docs/07-technical-docs/02-sequence-diagram.md)
- Project history: [roadmap](docs/05-roadmap.md) · [architecture and structure](docs/01-project-architecture.md) · [user guide](docs/04-user-guide.md)
- Original AI Applications proposal README (team, RACI, traffic-light idea): [docs/README-apps-proposal.md](docs/README-apps-proposal.md)

## AI tools used

- Claude Code (Anthropic): scaffolding of the pipeline, API and dashboard, and test writing. All code was run, tested and reviewed by the author.
