"""Store each experiment and its test scores in PostgreSQL."""
import os

import psycopg
from psycopg.types.json import Jsonb


def connect():
    return psycopg.connect(host=os.environ.get("DB_HOST", "db"), dbname=os.environ["POSTGRES_DB"],
                           user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"])


def save_experiment(conn, experiment, scores):
    """`experiment` is a dict with the experiments columns; `scores` yields (tx_id, timestep, label, score)."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO ml.experiments (model_version, description, trained_at, sklearn_version, seed, split, params, metrics) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING experiment_id",
            (experiment["model_version"], experiment["description"], experiment["trained_at"], experiment["sklearn_version"],
             experiment["seed"], Jsonb(experiment["split"]), Jsonb(experiment["params"]), Jsonb(experiment["metrics"])))
        experiment_id = cur.fetchone()[0]
        with cur.copy("COPY ml.test_scores (experiment_id, tx_id, timestep, label, score) FROM STDIN") as copy:
            for row in scores:
                copy.write_row((experiment_id, *row))
    conn.commit()
    return experiment_id
