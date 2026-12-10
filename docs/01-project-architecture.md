# Project architecture

This page has two parts. **Part 1** explains who does what, for readers who know traditional software architecture. **Part 2** is the project structure: folders, services, layers and rules. For the diagrams, see the [flow diagram](07-technical-docs/01-flow-diagram.md) and the [sequence diagram](07-technical-docs/02-sequence-diagram.md).

# Part 1 · Who does what

## The main idea

This is **not a request-and-response system**. In traditional software, a user sends a request and the system answers. Here, the data is **processed first, stored, and only then read**. This style is called a *batch data pipeline*.

## Comparison with traditional software

| In this project | In traditional software | Responsibility |
|---|---|---|
| `db` (PostgreSQL) | Database | Stores the clean data (silver) and the results (gold) |
| `trainer` | A build step in CI (continuous integration) | Produces an artefact, the trained model, and then stops |
| `model/registry/` | Artefact repository (Maven, npm) | Keeps every version of the model |
| `model-api` | A microservice with a single job | Receives rows and returns a score, a traffic light and reasons. It never touches the database |
| `pipeline` | A scheduled job (cron / batch) | Moves and transforms the data. It is the only service that writes to the database |
| `dashboard` | Frontend | Shows the results to the user |
| Bronze, silver, gold | Staging, domain and reporting tables | Each layer is cleaner than the one before |

## What makes it different

1. **There is no backend between the frontend and the database.** The dashboard reads PostgreSQL directly. This is common in data analysis and unusual in web applications.
2. **The model is a stateless service.** It behaves like a pure function: 165 numbers go in, three results come out. That is why both the pipeline and the dashboard can use it.
3. **Training and scoring are separate.** Training is slow and happens once. Scoring is fast and happens on every run. It is like compiling once and running many times.

## Responsibilities

| Component | Reads | Writes | Must not |
|---|---|---|---|
| `trainer` | Raw CSV files | `model/registry/` | Write to the database |
| `model-api` | `model/registry/` | Nothing | Read the database or the CSV files |
| `pipeline` | Raw CSV files, Bitcoin API, `model-api` | `silver`, `gold`, `ops`, `data/bronze/` | Train or load a model |
| `db` | Nothing (it is passive) | Its own storage | Contain business logic |
| `dashboard` | `gold`, `silver`, `ops`, `model-api` | Nothing | Change the stored data |

Keeping these limits makes each part easy to replace. For example, you can change the model without touching the ETL (extract, transform, load), because the pipeline only knows the API.

## Where things start

| What | Where it starts |
|---|---|
| The whole system | `docker compose up` |
| The data | The CSV files in `data/raw/elliptic/` |
| One pipeline run | `pipeline/etl/run.py`, which calls the stages in order |
| What the user sees | `dashboard/app.py` |

## Who calls whom

```text
CSV ──► pipeline ──writes──► db ◄──reads── dashboard
           │                                   │
           └──── asks for scores ──► model-api ◄── (CSV uploaded by hand)
```

Nobody calls the `pipeline`. It starts, does its work and stops (or sleeps and repeats if `PIPELINE_INTERVAL_MIN` is above 0). The other arrows are queries, not commands.

## A rule to avoid getting lost

For any file, ask yourself which layer it belongs to:

- If it reads a CSV, it is **bronze**.
- If it cleans the data, it is **silver**.
- If it stores a score, it is **gold**.
- If it only shows data, it is **presentation**.

## Why this design

- **One container per responsibility.** A change in one place does not break the others.
- **Medallion layers.** Each step can be run again and checked on its own, and a bug in the cleaning never destroys the original data.
- **Idempotent pipeline.** Running it twice does not duplicate rows.
- **Versioned models.** Several versions can score the same transactions, so they can be compared.

## Known simplification

The `trainer` reads the CSV files directly instead of the silver table. This keeps training independent from the pipeline, but it means the model and the pipeline apply the same cleaning rules in two places (`model/app/data.py` and `pipeline/etl/transform.py`).

---

# Part 2 · Project structure

```text
infra1/
├── README.md                    Project front page (kept at the root for GitHub)
├── docker-compose.yml           Orchestrates the 5 services (project name: elliptic-risk)
├── .env.example                 Settings template (copy to .env; .env is git-ignored)
├── .dockerignore
├── .gitignore                   Ignores .env, caches, .venv, trained models, data/raw/* (except the zip), data/bronze/
├── .gitattributes               Git LFS rule for data/raw/elliptic.zip
│
├── db/
│   └── init.sql                 Creates schemas silver, gold, ops, their tables and the view gold.light_by_timestep
│
├── common/                      Package shared by pipeline and dashboard
│   ├── pyproject.toml
│   └── txcommon/
│       ├── config.py            Reads environment variables, builds the Postgres connection
│       └── risk.py              Traffic-light thresholds (0.30 / 0.70) and to_light()
│
├── model/                       Model service (trainer + FastAPI API)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── data.py              Reads the Elliptic CSVs, temporal split (steps 1-34 train, 35-49 test)
│   │   ├── models.py            The two models: v1 logistic regression, v2 random forest
│   │   ├── train.py             Trains, evaluates and saves each model to the registry
│   │   └── main.py              FastAPI: /health, /models and /predict (score, light, reasons)
│   ├── tests/test_api.py        API tests
│   └── registry/                Trained models, one folder per version (model.joblib + metadata.json)
│
├── pipeline/                    ETL: bronze -> silver -> gold
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── etl/
│   │   ├── config.py            Pipeline settings (batch size, max rows, API URL, interval)
│   │   ├── extract.py           Stage 1, bronze: checks the CSVs, computes size and SHA-256
│   │   ├── transform.py         Stage 2, silver: joins classes and features, drops unknown, duplicates and invalid rows
│   │   ├── db.py                Loads silver and gold, run log, "pending for scoring" query
│   │   ├── http.py              HTTP client with retries (calls the model API and the Bitcoin API)
│   │   ├── network.py           Second source: Bitcoin blocks from the mempool.space API (bronze JSON -> silver rows)
│   │   ├── predict.py           Scores in batches of 500
│   │   └── run.py               Entry point: runs the stages in order, logs the run in ops.pipeline_runs
│   └── tests/                   test_transform.py, test_pipeline.py, test_network.py
│
├── dashboard/                   Streamlit app that reads the gold layer
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
│
├── notebooks/
│   └── explore_data.ipynb       Exploration of the dataset
│
├── data/
│   └── raw/
│       ├── elliptic.zip         Elliptic dataset, 149 MB, stored with Git LFS (tracked)
│       └── elliptic/            Unzipped files (git-ignored)
│           ├── elliptic_txs_features.csv
│           ├── elliptic_txs_classes.csv
│           └── elliptic_txs_edgelist.csv   Not used by the pipeline
│
└── docs/                        All project documentation, numbered like book chapters
    ├── 00-assignment/                 The two briefs: ETL Project 1 (slide photo) and the ML final project (PDF, summary, requirements matrix)
    ├── 01-project-architecture.md     This page: who does what, and the project structure
    ├── 02-data.md                     Data sources, files, labels and rules
    ├── 03-elliptic-dataset-card.md    Original Elliptic dataset description and citation
    ├── 04-user-guide.md               How to use the app
    ├── 05-roadmap.md                  Features, status, data sources, decisions log
    ├── 06-features/                   One page per feature (_template.md, F01 to F06 and F17)
    ├── 07-technical-docs/             Flow diagram and sequence diagram (Mermaid)
    ├── 08-ml-report/                  Outline and working notes of the written ML report
    └── README-apps-proposal.md        Old README of the AI Applications proposal
```

## Services (docker-compose)

| Service | What it does | Port |
|---|---|---|
| `db` | PostgreSQL 16 with schemas `silver`, `gold`, `ops` | - |
| `trainer` | Trains the models once and saves them to `model/registry/`, then exits | - |
| `model-api` | Serves the model chosen by `MODEL_VERSION`. Starts after `trainer` finishes | 8000 |
| `pipeline` | Runs the ETL once `db` and `model-api` are healthy | - |
| `dashboard` | Shows the gold layer | 8501 |

## Layers

| Layer | Where | What it holds |
|---|---|---|
| Bronze | `data/raw/elliptic/`, `data/bronze/network/` | Original CSVs, untouched (size and SHA-256 logged in `ops.pipeline_runs`), and the raw JSON answers of the Bitcoin API |
| Silver | `silver.transactions`, `silver.btc_blocks` | Labelled, validated rows (`tx_id`, `timestep`, `label`, 165 variables) and clean Bitcoin blocks |
| Gold | `gold.transaction_risk` | Score, traffic light and 3 reasons per transaction |

## Where things go

| If you add... | Put it in |
|---|---|
| A cleaning or loading step | `pipeline/etl/` |
| A new model or version | `model/app/models.py` (it appears in `model/registry/` after training) |
| A change to the thresholds or shared settings | `common/txcommon/` |
| A new chart or dashboard page | `dashboard/app.py` |
| A table or view | `db/init.sql` |
| A test | `model/tests/` or `pipeline/tests/`, next to the code it tests |
| Exploratory analysis | `notebooks/` |
| Any document | `docs/` (feature pages in `docs/06-features/`) |
| Raw public data | `data/raw/` |

## Documentation numbering

Files in `docs/` are numbered in reading order, like the chapters of a book. Start at `00` and keep two digits. A new chapter takes the next free number. Feature pages keep their feature id (`F01-...`) inside `06-features/`.

## Rules

- Raw data is **read-only**. Never edit the files in `data/raw/`.
- `data/raw/` is not versioned, except the LFS zip. To recreate the CSVs: `git lfs pull` and `unzip data/raw/elliptic.zip -d data/raw/`.
- Trained models (`model/registry/*`) are not versioned. `docker compose up` recreates them with the `trainer` service.
- `.env` holds the database password and is never committed. Copy `.env.example` to `.env`.
- A feature is not "Done" until its page in `docs/06-features/` is written (see the [roadmap](05-roadmap.md)).
