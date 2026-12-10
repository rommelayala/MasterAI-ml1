# Data

The project uses the **Elliptic Data Set** as its main data. There is no synthetic data. The data comes as a zip file. Unzip it before training the models or running the pipeline (see [where it lives in git](#where-it-lives-in-git)).

| Source | Location | Use | Status |
| --- | --- | --- | --- |
| Elliptic Data Set | `data/raw/elliptic/` and `data/raw/elliptic.zip` | Bronze layer: training, testing and the pipeline | Downloaded and in use. Loader: `pipeline/etl/transform.py` |

> The data is public and anonymised. No personal data is stored in this repository.

## Terminology

- **Feature**: a functionality of the app (F01, F02...). See the [roadmap](05-roadmap.md).
- **Variable**: an input column of the model, such as the 165 Elliptic variables. In machine learning these are often called "features"; here we avoid that word to prevent confusion.

## Elliptic Data Set (raw)

Bitcoin transaction graph with illicit / licit labels. Original source: [Kaggle, Elliptic Data Set](https://www.kaggle.com/ellipticco/elliptic-data-set). Mirror used: Hugging Face `yhoma/elliptic-bitcoin-dataset` (MIT license). More detail is in the [original dataset card](03-elliptic-dataset-card.md).

### Files

| File | Size | Rows | Content |
| --- | --- | --- | --- |
| `elliptic_txs_features.csv` | 690 MB | 203,769 | No header. Column 1 = `txId`, column 2 = time step (1 to 49), then 165 anonymous variables (93 local, 72 aggregated from one-hop neighbours). 167 columns in total. The time step is kept apart and is not a model variable |
| `elliptic_txs_classes.csv` | 3 MB | 203,769 | Header `txId,class` |
| `elliptic_txs_edgelist.csv` | 4 MB | 234,355 | Header `txId1,txId2`. Directed edge: Bitcoin flow between two transactions |

### Labels (`class`)

| Value | Meaning | Count | Share |
| --- | --- | --- | --- |
| `1` | Illicit (scam, ransomware, etc.) | 4,545 | 2.2% |
| `2` | Licit (exchange, service, etc.) | 42,019 | 20.6% |
| `unknown` | Not labelled | 157,205 | 77.1% |

Only 22.9% of the transactions are labelled, and only about 10% of those are illicit. Use Recall, Precision and F1, not accuracy.

### Rules for using it

- Split train and test **by time step**, never at random, to avoid mixing future and past (see the decisions log in `docs/05-roadmap.md`).
- Drop or treat `unknown` rows separately. They are not "licit".
- The 165 variables are anonymous, so Elliptic **cannot** test the three tax patterns (splitting, wash trading, unjustified sales). Reasons shown to the user come from variable importance, not from named patterns.

Load example:

```python
import pandas as pd

feats = pd.read_csv("data/raw/elliptic/elliptic_txs_features.csv", header=None)
classes = pd.read_csv("data/raw/elliptic/elliptic_txs_classes.csv")
edges = pd.read_csv("data/raw/elliptic/elliptic_txs_edgelist.csv")
```

### Where it lives in git

- `data/raw/` is git-ignored, **except** `data/raw/elliptic.zip` (149 MB), which is stored with **Git LFS** because GitHub rejects files over 100 MB.
- To get it on another machine, run `git lfs install` **before** `git clone`. Otherwise you get a small text pointer instead of the zip.
- To use it: `unzip data/raw/elliptic.zip -d data/raw/`.
- The free LFS plan has 1 GB of storage and 1 GB of bandwidth per month. Every clone or pull of the zip uses part of that bandwidth.

### Citation

Weber, M. et al. (2019). *Anti-money laundering in bitcoin: Experimenting with graph convolutional networks for financial forensics.* KDD '19 Workshop on Anomaly Detection in Finance. See the BibTeX in the [dataset card](03-elliptic-dataset-card.md).