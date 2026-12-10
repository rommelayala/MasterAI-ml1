import json
from datetime import datetime, timezone

import psycopg

PENDING_SQL = """
    SELECT s.tx_id, s.features FROM silver.transactions s
    LEFT JOIN gold.transaction_risk g ON g.tx_id = s.tx_id AND g.model_version = %s
    WHERE g.tx_id IS NULL ORDER BY s.tx_id
"""


def _now():
    return datetime.now(timezone.utc)


class PostgresRepository:
    def __init__(self, dsn):
        self.dsn, self.conn = dsn, None

    def __enter__(self):
        self.conn = psycopg.connect(self.dsn)
        return self

    def __exit__(self, *exc):
        self.conn.close()

    def _execute(self, query, params=()):
        with self.conn.cursor() as cur:
            cur.execute(query, params)
            rows = cur.fetchall() if cur.description else None
        self.conn.commit()
        return rows

    def rollback(self):
        self.conn.rollback()

    def start_run(self, run_id):
        self._execute("INSERT INTO ops.pipeline_runs (run_id, started_at, status) VALUES (%s, %s, 'running')", (run_id, _now()))

    def finish_run(self, run_id, status, stats):
        self._execute("UPDATE ops.pipeline_runs SET finished_at=%s, status=%s, stats=%s WHERE run_id=%s",
                      (_now(), status, json.dumps(stats, default=str), run_id))

    def save_silver(self, rows, run_id):
        query = ("INSERT INTO silver.transactions (tx_id, timestep, label, features, run_id) "
                 "VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING")
        with self.conn.cursor() as cur:
            cur.executemany(query, [(r["tx_id"], r["timestep"], r["label"], r["features"], run_id) for r in rows])
            inserted = cur.rowcount
        self.conn.commit()
        return inserted

    def save_blocks(self, rows, run_id):
        query = ("INSERT INTO silver.btc_blocks (height, block_hash, block_time, tx_count, size_bytes, weight, median_fee_sat_vb, run_id) "
                 "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (height) DO NOTHING")
        with self.conn.cursor() as cur:
            cur.executemany(query, [(r["height"], r["block_hash"], r["block_time"], r["tx_count"], r["size_bytes"],
                                     r["weight"], r["median_fee_sat_vb"], run_id) for r in rows])
            inserted = cur.rowcount
        self.conn.commit()
        return inserted

    def pending_for_scoring(self, model_version):
        return self._execute(PENDING_SQL, (model_version,))

    def save_gold(self, rows, run_id):
        query = ("INSERT INTO gold.transaction_risk (tx_id, model_version, score, light, reasons, run_id) "
                 "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING")
        with self.conn.cursor() as cur:
            cur.executemany(query, [(r["tx_id"], r["model_version"], r["score"], r["light"],
                                     json.dumps(r["reasons"]), run_id) for r in rows])
            inserted = cur.rowcount
        self.conn.commit()
        return inserted
