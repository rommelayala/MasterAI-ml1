# Project structure

A small batch system: train once, store the results, show them.

```text
Elliptic CSV ──► trainer ──► model/registry/   (model.joblib per version)
                    │
                    └──────► db (PostgreSQL) ◄── dashboard
                             ml.experiments, ml.test_scores
```

| Part | Reads | Writes |
|---|---|---|
| `trainer` | `data/raw/elliptic/` | `model/registry/`, `ml.experiments`, `ml.test_scores` |
| `db` | nothing (passive) | its volume `pgdata` |
| `dashboard` | the database | nothing |

## Folders

| Folder | Content |
|---|---|
| `model/app/` | `data.py` loads the labelled rows, `train.py` trains and evaluates, `db.py` saves the results |
| `model/tests/` | Tests of loading, metrics and training |
| `dashboard/app.py` | The Streamlit app |
| `db/init.sql` | The two tables. It runs only when the database volume is empty |
| `data/raw/` | Elliptic files. Read-only |
| `notebooks/` | Data analysis (F19) |
| `docs/` | Documentation, numbered like a book |

## Tables

- `ml.experiments`: one row per trained model and run (version, parameters, split, seed, metrics). Retraining adds rows;
  history is kept.
- `ml.test_scores`: the score of every test transaction for each experiment.

## Documentation numbering

Files and folders in `docs/` start with a two-digit number in reading order, like the chapters of a book (`00` reference
material, `01` structure, `02` data, then the project chapters, user guide and roadmap, feature pages). A new chapter
takes the next free number. Feature pages keep their own id (`F19-...`) inside `06-features/`. When you rename or insert
a chapter, use `git mv` and check that no link breaks.

## Rules

- Never edit the files in `data/raw/`.
- Split by time step, never at random.
- `.env` holds the password and is not committed.
- A feature is not Done until its page in `docs/06-features/` is complete.
