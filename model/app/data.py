"""Load the labelled Elliptic rows. The features file has no header; `unknown` rows are dropped."""
from pathlib import Path

import numpy as np
import pandas as pd

N_FEATURES = 165  # 93 local + 72 aggregated (the time step is kept apart)
LABELS = {"1": 1, "2": 0}  # Elliptic: 1 = illicit, 2 = licit; "unknown" is dropped
CHUNK = 20_000


def load_labelled(raw_dir, max_rows=0):
    """Return (tx_id, timestep, label, X) for labelled transactions only."""
    raw = Path(raw_dir)
    classes = pd.read_csv(raw / "elliptic_txs_classes.csv", dtype=str)
    classes = classes[classes["class"].isin(LABELS)]
    label_of = dict(zip(classes["txId"].astype("int64"), classes["class"].map(LABELS)))

    ids, steps, labels, mats = [], [], [], []
    for chunk in pd.read_csv(raw / "elliptic_txs_features.csv", header=None, chunksize=CHUNK,
                             dtype={c: np.float32 for c in range(1, N_FEATURES + 2)}, converters={0: lambda v: int(v)}):
        chunk = chunk[chunk[0].isin(label_of)]
        ids.append(chunk[0].to_numpy(dtype="int64"))
        steps.append(chunk[1].to_numpy(dtype="int16"))
        labels.append(np.array([label_of[i] for i in ids[-1]], dtype="int8"))
        mats.append(chunk.iloc[:, 2:2 + N_FEATURES].to_numpy(dtype="float32"))
    tx_id, timestep, label, X = (np.concatenate(a) for a in (ids, steps, labels, mats))
    if max_rows:
        tx_id, timestep, label, X = tx_id[:max_rows], timestep[:max_rows], label[:max_rows], X[:max_rows]
    return tx_id, timestep, label, X
