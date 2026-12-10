"""BRONZE: the original Elliptic CSVs, read as they are. We only record their size and hash for traceability."""
import hashlib
from pathlib import Path

FILES = ("elliptic_txs_classes.csv", "elliptic_txs_features.csv", "elliptic_txs_edgelist.csv")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bronze_manifest(raw_dir):
    raw = Path(raw_dir)
    missing = [n for n in FILES if not (raw / n).exists()]
    if missing:
        raise FileNotFoundError(f"Missing bronze files in {raw}: {missing}. Unzip data/raw/elliptic.zip first.")
    return {n: {"bytes": (raw / n).stat().st_size, "sha256": sha256_file(raw / n)} for n in FILES[:2]}
