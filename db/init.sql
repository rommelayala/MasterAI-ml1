CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS ops;

CREATE TABLE IF NOT EXISTS ops.pipeline_runs (
    run_id       TEXT PRIMARY KEY,
    started_at   TIMESTAMPTZ NOT NULL,
    finished_at  TIMESTAMPTZ,
    status       TEXT NOT NULL,
    stats        JSONB
);

-- SILVER: labelled Elliptic transactions only (unknown rows dropped), typed and deduplicated
CREATE TABLE IF NOT EXISTS silver.transactions (
    tx_id      BIGINT PRIMARY KEY,
    timestep   SMALLINT NOT NULL,
    label      SMALLINT NOT NULL CHECK (label IN (0, 1)),  -- 1 = illicit, 0 = licit
    features   REAL[] NOT NULL,
    run_id     TEXT NOT NULL REFERENCES ops.pipeline_runs(run_id)
);
CREATE INDEX IF NOT EXISTS ix_silver_timestep ON silver.transactions (timestep);

-- SILVER (second source): recent Bitcoin blocks from the mempool.space API
CREATE TABLE IF NOT EXISTS silver.btc_blocks (
    height             BIGINT PRIMARY KEY,
    block_hash         TEXT NOT NULL UNIQUE,
    block_time         TIMESTAMPTZ NOT NULL,
    tx_count           INTEGER NOT NULL,
    size_bytes         INTEGER NOT NULL,
    weight             INTEGER NOT NULL,
    median_fee_sat_vb  REAL,
    run_id             TEXT NOT NULL REFERENCES ops.pipeline_runs(run_id)
);

-- GOLD: model output per transaction and model version
CREATE TABLE IF NOT EXISTS gold.transaction_risk (
    tx_id          BIGINT NOT NULL REFERENCES silver.transactions(tx_id),
    model_version  TEXT NOT NULL,
    score          REAL NOT NULL,
    light          TEXT NOT NULL CHECK (light IN ('green', 'yellow', 'red')),
    reasons        JSONB,
    run_id         TEXT NOT NULL REFERENCES ops.pipeline_runs(run_id),
    PRIMARY KEY (tx_id, model_version)
);

CREATE OR REPLACE VIEW gold.light_by_timestep AS
SELECT g.model_version, s.timestep, g.light,
       COUNT(*) AS n,
       SUM(s.label) AS n_illicit
FROM gold.transaction_risk g JOIN silver.transactions s USING (tx_id)
GROUP BY g.model_version, s.timestep, g.light;
