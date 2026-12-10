CREATE SCHEMA IF NOT EXISTS ml;

-- One row per trained model and run. History is kept: re-training adds rows, it never overwrites.
CREATE TABLE IF NOT EXISTS ml.experiments (
    experiment_id    SERIAL PRIMARY KEY,
    model_version    TEXT NOT NULL,
    description      TEXT NOT NULL,
    trained_at       TIMESTAMPTZ NOT NULL,
    sklearn_version  TEXT NOT NULL,
    seed             INTEGER NOT NULL,
    split            JSONB NOT NULL,
    params           JSONB NOT NULL,
    metrics          JSONB NOT NULL
);

-- Score of every test transaction (time steps never seen in training) for each experiment.
CREATE TABLE IF NOT EXISTS ml.test_scores (
    experiment_id  INTEGER NOT NULL REFERENCES ml.experiments(experiment_id) ON DELETE CASCADE,
    tx_id          BIGINT NOT NULL,
    timestep       SMALLINT NOT NULL,
    label          SMALLINT NOT NULL CHECK (label IN (0, 1)),
    score          DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (experiment_id, tx_id)
);
