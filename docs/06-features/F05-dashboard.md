# F05 — Dashboard

| | |
|---|---|
| **Status** | Done |
| **Files** | `dashboard/app.py` |

## Goal

Show the model comparison and the results to the class in a live demo.

## What it shows

Model comparison (recall, precision, F1, confusion matrix), the traffic light by time step, the 15 highest-risk
transactions and the experiment history. It reads only the database, and every number is on the test time steps.

## Next

The threshold slider and the per-time-step chart are part of [F22](F22-evaluation.md); the case view is part of
[F23](F23-interpretation.md).

## Limits

- Traffic-light limits (0.30 / 0.70) are initial values.
- Verified with Streamlit's `AppTest` (no exceptions, tables and metrics rendered). There is no automatic test in the
  repository.
