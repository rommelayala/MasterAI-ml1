# Flow diagram: from the raw CSV to the dashboard

The whole process in three blocks: **prepare** (once), **pipeline** (each run) and **see the result**. Code in `pipeline/etl/run.py`.

```mermaid
flowchart TD
    START(["🚀 docker compose up"])

    subgraph PREP["1 · Prepare (once)"]
        direction TB
        DB[("🗄️ Database<br/>empty tables")]
        TRAIN["🧠 Trainer<br/>learns from steps 1-34"]
        MODELS[/"📦 Saved models<br/>v1 simple · v2 forest"/]
        API["🔌 Model API<br/>ready to answer"]
        TRAIN --> MODELS --> API
    end

    subgraph PIPE["2 · Pipeline (each run)"]
        direction TB
        E["🥉 Bronze<br/>check the CSV files<br/>and fingerprint them"]
        T["🥈 Silver<br/>keep only labelled rows<br/>remove duplicates and errors"]
        N["🌐 Bitcoin API<br/>recent blocks, retries,<br/>raw JSON kept, then cleaned"]
        S["💾 Save silver<br/>46,564 rows"]
        P["🎯 Score<br/>ask the model API<br/>500 rows at a time"]
        G["🥇 Gold<br/>score + traffic light<br/>+ 3 reasons"]
        E --> N --> T --> S --> P --> G
    end

    subgraph SEE["3 · See the result"]
        direction TB
        DASH["📊 Dashboard<br/>localhost:8501"]
        USER(["👤 Analyst"])
        DASH --> USER
    end

    FAIL["⚠️ Something failed<br/>undo changes and<br/>log the error"]

    START --> PREP
    DB --> E
    API --> E
    P <-->|"rows ⇄ scores"| API
    G --> DASH
    PIPE -. "any error" .-> FAIL
    G --> LOOP{"Repeat?"}
    LOOP -->|"interval > 0"| E
    LOOP -->|"no"| DONE(["✅ Done"])

    classDef prep fill:#ede9fe,stroke:#7c3aed,color:#1e1b4b
    classDef bronze fill:#fde68a,stroke:#b45309,color:#451a03
    classDef silver fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef gold fill:#fef08a,stroke:#ca8a04,color:#422006
    classDef see fill:#bbf7d0,stroke:#16a34a,color:#052e16
    classDef bad fill:#fecaca,stroke:#dc2626,color:#450a0a
    class DB,TRAIN,MODELS,API prep
    class E,N bronze
    class T,S silver
    class P,G gold
    class DASH,USER,DONE see
    class FAIL bad
```

## Reading guide

| Step | File | Result |
| --- | --- | --- |
| Bronze (extract) | `pipeline/etl/extract.py` | Size and SHA-256 of `classes` and `features` saved in `ops.pipeline_runs`. The CSVs are not changed |
| Bitcoin API (second source) | `pipeline/etl/network.py` | Recent blocks with retries and pagination. Raw JSON in `data/bronze/network/`, clean rows in `silver.btc_blocks`. If the API is down, the error is logged and the Elliptic flow continues |
| Silver (transform) | `pipeline/etl/transform.py` | 46,564 labelled rows (1 illicit, 0 licit) with 165 variables |
| Save silver | `pipeline/etl/db.py` | `silver.transactions` |
| Score | `pipeline/etl/predict.py` | Calls `POST /predict` with `explain: true` |
| Gold | `pipeline/etl/db.py` | `gold.transaction_risk` |
| Dashboard | `dashboard/app.py` | Reads the gold layer |

**Idempotency:** running twice does not duplicate rows (`ON CONFLICT DO NOTHING`) and only rows without a score for the chosen `model_version` are sent to the API.