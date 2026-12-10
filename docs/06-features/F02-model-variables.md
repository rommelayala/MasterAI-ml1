# F02 — Model input variables from Elliptic

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `model/app/data.py`, `model/app/train.py`, `model/app/models.py` |
| **Version** | v0.1 |

## Goal
Decide what the model receives as input, so every model version and the API use exactly the same variables.

## Acceptance criteria
- [x] The input is the 165 Elliptic variables `f1`..`f165`, in the original order.
- [x] The time step is **not** an input (it is only used for the split).
- [x] The API rejects any row that does not have 165 values.
- [x] The statistics used for explanations (mean and standard deviation) come from the training steps only.

## How it works
- `data.py` keeps columns 3 to 167 of `elliptic_txs_features.csv` (93 local and 72 aggregated variables) and names them `f1`..`f165`.
- No new variables are built: Elliptic variables are already normalised and anonymous.
- `train.py` stores the mean and standard deviation of each variable, computed on steps 1-34, inside the saved model. They are used to say how unusual a value is (see [F06](F06-explanations.md)).
- Logistic regression adds a `StandardScaler` inside its own pipeline. The random forest does not need it.

## How to use it
Nothing to do: the pipeline and the dashboard send the 165 variables to `POST /predict`.

## Result
A single, fixed input format. A row with a different number of variables returns HTTP 422: "Each row needs exactly 165 variables".

## Limits and risks
- Variables are anonymous, so no business meaning can be given to them.
- The graph structure (`edgelist`) is not used.

## Tests
`model/tests/test_api.py` checks that wrong-sized rows are rejected.
