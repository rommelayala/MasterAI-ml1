# F01 — Load and prepare the Elliptic data

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `pipeline/etl/extract.py` (bronze), `pipeline/etl/transform.py` (silver), `model/app/data.py` (loader for training) |
| **Version** | v0.1 |

## Goal
Load the Elliptic Bitcoin tables, keep the labelled transactions and split them by time step, so the model can be trained and tested on real, public data. Details of the files are in [02-data.md](../02-data.md).

## Acceptance criteria
- [x] The loader reads `data/raw/elliptic/` (after `unzip data/raw/elliptic.zip -d data/raw/`).
- [x] The variables and the classes are joined by `txId`. The edge list is **not used** (see limits).
- [x] `unknown` rows are removed from training and testing (4,545 illicit + 42,019 licit remain).
- [x] Labels are mapped to `1 = illicit`, `0 = licit`.
- [x] Train/test split is by time step (train on steps 1-34, test on 35-49), never random.
- [x] The result is reproducible (seed 42 in the models).

## How it works
Two code paths read the same CSVs with the same rules:

1. **Pipeline (silver).** `extract.py` checks the files and records size and SHA-256. `transform.py` reads `elliptic_txs_classes.csv`, keeps classes `1` and `2`, then streams `elliptic_txs_features.csv` (no header) in chunks of 20,000 rows. For each labelled row it drops duplicates and rows without 165 finite numbers, and keeps `tx_id`, `timestep`, `label` and the 165 variables. The result goes to `silver.transactions`.
2. **Trainer.** `model/app/data.py` does the same filter and returns arrays for training. Time steps 1-34 train and 35-49 test.

Variable columns: the file has 167 columns: `txId`, time step, then 165 anonymous variables (93 local + 72 aggregated from one-hop neighbours). The time step is stored separately and is **not** a model variable.

## How to use it
Automatically, with the whole stack. See the [user guide](../04-user-guide.md):

```bash
docker compose run --rm pipeline          # bronze -> silver -> gold
```

To limit the rows while testing, set `MAX_ROWS` in `.env`.

## Result

| Measure | Value |
|---|---|
| Rows in the raw files | 203,769 |
| `unknown` dropped | 157,205 |
| Kept in silver | 46,564 (4,545 illicit, 42,019 licit) |
| Train (steps 1-34) | 29,894 |
| Test (steps 35-49) | 16,670 (1,083 illicit) |

Counts are taken from `README.md` and the model `metadata.json`. The per-run counts are in `ops.pipeline_runs.stats`.

## Limits and risks
- Only about 10% of the labelled rows are illicit, so use Recall, Precision and F1.
- Variables are anonymous: no business reasons can be read from them.
- Dataset shift between time steps is known in Elliptic.
- `elliptic_txs_edgelist.csv` (234,355 edges) is not used: the graph structure is not exploited, only the neighbour information already aggregated in the variables.
- The trainer reads the CSV directly, not the silver table.

## Tests
`pipeline/tests/test_transform.py` (4 tests) covers unknown rows and label mapping, duplicates, invalid rows (missing values) and the `MAX_ROWS` limit. Run:

```bash
docker compose run --rm --no-deps --entrypoint "" pipeline python -m pytest -q tests
```
