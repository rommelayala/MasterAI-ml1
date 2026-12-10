# F05 — Streamlit app: traffic light and network activity

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `dashboard/app.py`, `dashboard/Dockerfile` |
| **Version** | v0.1 |

## Goal
Let a user see the risk of the scored transactions and try their own CSV.

## Acceptance criteria
- [x] Model version selector and quality metrics.
- [x] Traffic-light counts and a chart per time step.
- [x] Highest-risk transactions.
- [x] Bitcoin network activity from the API source ([F17](F17-bitcoin-network-source.md)).
- [x] History of pipeline runs.

## How it works
The dashboard reads the gold layer (`gold.light_by_timestep`, `gold.transaction_risk`) and the run history from PostgreSQL. The model list goes through the model API. The network section reads `silver.btc_blocks`.

## How to use it
Open http://localhost:8501. Step-by-step in the [user guide](../04-user-guide.md).

## Result
One page with six sections, from model quality to pipeline runs.

## Limits and risks
- No authentication: local use only.
- The gold counts include the training steps, so they look better than on new data.
- Query results are cached for 60 seconds.

## Tests
No automatic test of the dashboard. It was checked by hand against the running stack.
