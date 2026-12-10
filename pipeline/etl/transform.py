"""SILVER: keep labelled rows only (illicit/licit), drop unknown, deduplicate, validate shape."""
import numpy as np

N_FEATURES = 165
LABELS = {"1": 1, "2": 0}
CHUNK = 20_000


def transform(raw_dir, max_rows=0):
    import pandas as pd
    from pathlib import Path

    raw = Path(raw_dir)
    classes = pd.read_csv(raw / "elliptic_txs_classes.csv", dtype=str)
    stats = {"raw_classes": len(classes), "unknown_dropped": int((~classes["class"].isin(LABELS)).sum())}
    classes = classes[classes["class"].isin(LABELS)]
    label_of = dict(zip(classes["txId"].astype("int64"), classes["class"].map(LABELS)))

    rows, seen, raw_rows = [], set(), 0
    for chunk in pd.read_csv(raw / "elliptic_txs_features.csv", header=None, chunksize=CHUNK, dtype={c: np.float32 for c in range(1, N_FEATURES + 2)},
                             converters={0: lambda v: int(v)}):
        raw_rows += len(chunk)
        chunk = chunk[chunk[0].isin(label_of)]
        for rec in chunk.itertuples(index=False, name=None):
            tx = int(rec[0])
            if tx in seen:
                stats["duplicate_dropped"] = stats.get("duplicate_dropped", 0) + 1
                continue
            seen.add(tx)
            feats = [float(v) for v in rec[2:2 + N_FEATURES]]
            if len(feats) != N_FEATURES or not np.isfinite(feats).all():
                stats["invalid_dropped"] = stats.get("invalid_dropped", 0) + 1
                continue
            rows.append({"tx_id": tx, "timestep": int(rec[1]), "label": int(label_of[tx]), "features": feats})
            if max_rows and len(rows) >= max_rows:
                break
        if max_rows and len(rows) >= max_rows:
            break
    stats.update(raw_rows=raw_rows, kept=len(rows), illicit=sum(r["label"] for r in rows))
    return rows, stats
