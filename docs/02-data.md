# Data

Main data: the **Elliptic Bitcoin dataset**, a public and anonymised graph of Bitcoin transactions labelled illicit or
licit (MIT licence). No synthetic data and no personal data. Source:
[Kaggle](https://www.kaggle.com/ellipticco/elliptic-data-set); copy used: Hugging Face `yhoma/elliptic-bitcoin-dataset`.
Original description: [dataset card](03-elliptic-dataset-card.md).

## Files (`data/raw/elliptic/`)

| File | Rows | Content |
|---|---|---|
| `elliptic_txs_features.csv` (690 MB) | 203,769 | No header. Column 1 `txId`, column 2 time step (1-49), then 165 anonymous variables (93 local, 72 aggregated from neighbours). The time step is not a model variable |
| `elliptic_txs_classes.csv` | 203,769 | `txId,class` |
| `elliptic_txs_edgelist.csv` | 234,355 | Bitcoin flow between two transactions. Not used yet |

## Labels

| Class | Meaning | Count | Share |
|---|---|---|---|
| `1` | Illicit (scam, ransomware...) | 4,545 | 2.2 % |
| `2` | Licit (exchange, service...) | 42,019 | 20.6 % |
| `unknown` | Not labelled | 157,205 | 77.1 % |

Only 22.9 % is labelled, and about 10 % of that is illicit.

## Rules

- Split by **time step**, never at random.
- `unknown` rows are dropped. They are not "licit".
- The variables are anonymous, so Elliptic **cannot** test tax patterns (splitting, wash trading, unjustified sales).
- Variables, distributions, missing values and biases are **not analysed yet**: that is
  [F19](06-features/F19-dataset-analysis.md). Do not state any of them before the notebook computes it.

## Where it lives in git

`data/raw/` is git-ignored except `data/raw/elliptic.zip` (149 MB, Git LFS). Run `git lfs install` **before** `git
clone`, then `unzip data/raw/elliptic.zip -d data/raw/`.

## Citation

Weber, M. et al. (2019). *Anti-money laundering in bitcoin: Experimenting with graph convolutional networks for
financial forensics.* KDD '19 Workshop on Anomaly Detection in Finance. BibTeX in the [dataset
card](03-elliptic-dataset-card.md).
