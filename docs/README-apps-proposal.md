# Lintern Cripto Operations (MVP v0.1)

A tool that checks crypto transactions and shows a risk traffic light (green, yellow or red) with the reason. The model is trained on the public Elliptic Bitcoin dataset: 203,769 real, anonymised Bitcoin transactions labelled illicit or licit. Many crypto users and small platforms cannot tell which transactions look suspicious; our app flags them early.

**Key strengths**

- **Simple to use:** upload a CSV of transactions and get a result in seconds, with no technical knowledge.
- **Explainable:** every colour comes with a clear reason, not just a score.
- **Safe by design:** public, anonymised data only (Elliptic). No personal data (GDPR-friendly).
- **Measured honestly:** we report Recall, Precision and F1, because accuracy is misleading with rare fraud cases.
- **Built to grow:** a small MVP now, with clear steps to add more datasets and tax-specific patterns.

## Team and responsibilities (RACI)

| Member | Lead role |
| --- | --- |
| *Name 1* | Technical |
| *Name 2* | Business / Strategy |
| *Name 3* | Communication / Leadership |
| *Name 4* | Design & Responsible AI |

**R** = Responsible (does the work) · **A** = Accountable (final decision, only one per task) · **C** = Consulted · **I** = Informed

| Task | Technical | Business | Communication | Design & Resp. AI |
| --- | --- | --- | --- | --- |
| Elliptic data preparation and variables | **A/R** | C | I | C |
| Model training and evaluation | **A/R** | I | I | C |
| Streamlit app and deployment | **A/R** | I | I | C |
| User interface and user tests (3-5 people) | C | I | C | **A/R** |
| Bias and failure check | R | I | I | **A** |
| EU AI Act and GDPR analysis | C | C | I | **A/R** |
| Problem, value and business viability | C | **A/R** | C | I |
| AI Product Brief | C | R | **A** | R |
| Pitch, slides and demo video | R | R | **A/R** | R |
| README and documentation | R | I | **A** | C |

### Files

Full directory tree: docs/01-project-architecture.md.

| File | Role |
| --- | --- |
| `src/generate_data.py` | Stub from the old synthetic plan. To be replaced by the Elliptic loader (F01) |
| `src/features.py` | Builds the model input variables from the Elliptic tables |
| `src/train.py` | Trains and evaluates the models |
| `streamlit_app.py` | User interface |

## How to run

```bash
pip install -r requirements.txt
git lfs pull                                  # fetch data/raw/elliptic.zip
unzip data/raw/elliptic.zip -d data/raw/       # creates data/raw/elliptic/
python src/train.py
streamlit run streamlit_app.py
```

## Architecture

```mermaid
flowchart LR
    subgraph OFFLINE["Offline: build the model"]
        G["data/raw/elliptic/<br/>txs_features + txs_classes + txs_edgelist"] --> D["Keep labelled rows<br/>(drop unknown)"]
        D --> F["features.py<br/>model variables"]
        F --> S["Split by time step<br/>(not random)"]
        S --> T["train.py<br/>Random Forest vs Logistic Regression"]
        T --> E["Evaluation<br/>Recall, Precision, F1"]
        T --> M[("model.pkl")]
    end

    subgraph ONLINE["Online: use the model"]
        U(["User"]) -->|uploads CSV| A["streamlit_app.py"]
        A --> F2["features.py<br/>same variables"]
        F2 --> P["Model prediction"]
        M --> P
        P --> L{"Traffic light"}
        L --> GR["Green: low risk"]
        L --> YE["Yellow: review"]
        L --> RD["Red: high risk + reason"]
    end
```

### What the model learns

```mermaid
flowchart TB
    R["Elliptic transaction"] --> L["94 local variables<br/>(the transaction itself)"]
    R --> A["72 aggregated variables<br/>(one-hop neighbours)"]
    L & A --> RF["Random Forest"]
    RF --> OUT["Illicit probability → traffic light"]
```

The app cannot give a reason in business terms (for example "split sales"). Reasons are based on the most important variables. Tax-specific patterns (splitting, wash trading, unjustified sales).

## Documentation

- User guide
- Roadmap and feature log
- Data documentation
- Project structure

## Data Sources

- **Main dataset:** Elliptic Bitcoin dataset (public, MIT license)
- Elliptic dataset card
- Raw files: `data/raw/elliptic/` (the zip is stored with Git LFS)

## AI tools used

- Pending to decide (guidance and review)

## What breaks

TODO: dataset shift, edge cases, limitations.