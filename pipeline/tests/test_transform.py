import numpy as np

from etl.transform import N_FEATURES, transform


def write_raw(tmp_path, labels, rows):
    (tmp_path / "elliptic_txs_classes.csv").write_text("txId,class\n" + "".join(f"{i},{c}\n" for i, c in labels))
    lines = [",".join([str(i), str(step)] + [f"{v}" for v in np.full(N_FEATURES, 0.5)]) for i, step in rows]
    (tmp_path / "elliptic_txs_features.csv").write_text("\n".join(lines) + "\n")


def test_unknown_rows_are_dropped_and_labels_mapped(tmp_path):
    write_raw(tmp_path, [(10, "1"), (11, "2"), (12, "unknown")], [(10, 1), (11, 2), (12, 3)])
    rows, stats = transform(tmp_path)
    assert [r["tx_id"] for r in rows] == [10, 11]
    assert [r["label"] for r in rows] == [1, 0]
    assert stats["unknown_dropped"] == 1 and stats["kept"] == 2 and stats["illicit"] == 1
    assert len(rows[0]["features"]) == N_FEATURES


def test_duplicates_are_dropped(tmp_path):
    write_raw(tmp_path, [(10, "1")], [(10, 1), (10, 1)])
    rows, stats = transform(tmp_path)
    assert len(rows) == 1 and stats["duplicate_dropped"] == 1


def test_max_rows_limits_output(tmp_path):
    write_raw(tmp_path, [(i, "2") for i in range(5)], [(i, 1) for i in range(5)])
    rows, _ = transform(tmp_path, max_rows=2)
    assert len(rows) == 2


def test_invalid_rows_are_dropped(tmp_path):
    write_raw(tmp_path, [(10, "1"), (11, "2")], [(10, 1), (11, 2)])
    features = tmp_path / "elliptic_txs_features.csv"
    first, second = features.read_text().splitlines()
    features.write_text(first.replace("0.5", "nan", 1) + "\n" + second + "\n")  # row 10 gets a missing value
    rows, stats = transform(tmp_path)
    assert [r["tx_id"] for r in rows] == [11]
    assert stats["invalid_dropped"] == 1
