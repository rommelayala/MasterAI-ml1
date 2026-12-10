# Sequence diagram: who talks to whom

Order of the calls between services during `docker compose up` and one pipeline run. Read it from top to bottom.

```mermaid
sequenceDiagram
    autonumber
    actor U as 👤 Analyst
    participant C as 🐳 Compose
    participant TR as 🧠 Trainer
    participant API as 🔌 Model API
    participant P as ⚙️ Pipeline
    participant DB as 🗄️ Database
    participant D as 📊 Dashboard
    participant BTC as 🌐 Bitcoin API

    U->>C: docker compose up

    rect rgb(237, 233, 254)
    Note over C,API: 1 · Prepare (once)
    C->>DB: start (creates silver, gold, ops)
    C->>TR: start
    TR->>TR: read the CSVs and train v1 and v2
    TR-->>C: finished, models saved
    C->>API: start with MODEL_VERSION
    API-->>C: healthy (GET /health)
    end

    rect rgb(254, 249, 195)
    Note over P,DB: 2 · Pipeline run
    C->>P: start (database and API are ready)
    P->>DB: open a run (status: running)
    P->>P: 🥉 bronze: check CSVs, fingerprint
    loop 3 pages of blocks
        P->>BTC: GET /v1/blocks (retry if it fails)
        BTC-->>P: 15 blocks
    end
    P->>DB: save raw JSON (bronze) and clean blocks (silver)
    P->>P: 🥈 silver: clean and join
    P->>DB: save silver
    P->>DB: which rows have no score yet?
    DB-->>P: pending rows

    loop every 500 rows
        P->>API: POST /predict
        API-->>P: score, light, 3 reasons
    end

    P->>DB: 🥇 save gold
    P->>DB: close the run (success)
    end

    opt ⚠️ any step fails
        P->>DB: undo changes, close the run (failed)
    end

    rect rgb(187, 247, 208)
    Note over U,D: 3 · See the result
    C->>D: start
    U->>D: open localhost:8501
    D->>DB: read gold
    DB-->>D: scores and lights
    D-->>U: traffic light per transaction
    end
```

## Notes

- `trainer` finishes before `model-api` starts (`service_completed_successfully`).
- The pipeline never loads the model: it only calls `POST /predict`. Changing `MODEL_VERSION` in `.env` switches the model without touching the ETL.
- Other API endpoints: `GET /health` and `GET /models`.
- The traffic light is `green`, `yellow` or `red` (`common/txcommon/risk.py`). Thresholds: 0.30 and 0.70.