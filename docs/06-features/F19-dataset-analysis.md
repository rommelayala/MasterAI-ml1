# F19 — Dataset analysis

| | |
|---|---|
| **Status** | Planned |
| **Files** | `notebooks/explore_data.ipynb` (extend or add `notebooks/02_dataset_analysis.ipynb`), `docs/02-data.md` |

## Goal

Describe the Elliptic variables, distributions, missing values and potential biases (component 2 of the brief). Today
the notebook only shows `head()`.

## Acceptance criteria

- [ ] Missing values counted per column and the result written (do not assume there are none).
- [ ] Duplicates and constant columns checked.
- [ ] Distributions of representative variables per group (93 local, 72 aggregated), with skewness and outliers.
- [ ] Class balance overall and per time step, with a chart of the illicit share over time.
- [ ] Bias section: label selection (77 % unknown), label source, temporal shift, graph leakage in the aggregated
      variables, anonymity.
- [ ] Every number in the report comes from a notebook cell that can be re-run.

## How it works

A notebook that reads the raw CSVs (read-only), computes the checks above and saves figures to
`docs/07-ml-report/figures/`. The findings are summarised in `docs/02-data.md`.

## Limits and risks

- The 690 MB features file needs chunked reading.
- Variables are anonymous: describe statistics, not meanings.

## Tests

Run the notebook top to bottom on a clean kernel.
