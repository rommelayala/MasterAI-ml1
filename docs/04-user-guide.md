# User Guide

How to use **Lintern Cripto Operations**, a tool that checks Bitcoin transactions and shows a risk traffic light.

> This tool is a prototype. It gives a risk signal, not a legal or tax opinion. Use **public or anonymised data only**, never real personal data.

## 1. Start the app

Requires Docker with Docker Compose, and Git LFS.

```bash
git lfs pull                                   # fetch data/raw/elliptic.zip
unzip data/raw/elliptic.zip -d data/raw/       # creates data/raw/elliptic/
cp .env.example .env                           # change POSTGRES_PASSWORD
docker compose up -d --build db trainer model-api dashboard
docker compose run --rm pipeline               # about 1 minute
```

| What | Where |
|---|---|
| Dashboard | http://localhost:8501 |
| API documentation | http://localhost:8000/docs |

The first start trains both models (the `trainer` service), so it takes a few minutes. To stop everything: `docker compose down` (add `-v` to also delete the database).

## 2. Read the dashboard

From top to bottom:

| Section | What it shows |
|---|---|
| **Model version** | Choose `v1-logistic-regression` or `v2-random-forest`. Everything below changes with it |
| **Model quality** | Recall, Precision and F1 on the test set (time steps 35-49, never seen in training), and a table comparing both models |
| **Traffic light of scored transactions** | Count of green, yellow and red, and a bar chart per time step |
| **Highest-risk transactions** | The 15 highest scores, with the real label |
| **Bitcoin network activity** | The latest blocks loaded from the public mempool.space API: latest block, average transactions per block, median fee and a chart. The model does not score these blocks |
| **Pipeline runs** | History of the last 10 runs: status, times and statistics |

If the traffic-light section says "No data yet", run the pipeline: `docker compose run --rm pipeline`.

## 3. Read the result

Each transaction gets a probability of being illicit between 0 and 1, shown as a traffic light.

| Colour | Risk score | Meaning | What to do |
|---|---|---|---|
| 🟢 Green | below 0.30 | Low risk. Looks like a licit transaction | Nothing |
| 🟡 Yellow | 0.30 to 0.70 | Some signs of risk | Review the transaction manually |
| 🔴 Red | 0.70 or more | High risk. Similar to known illicit transactions | Review the transaction first |

> The limits 0.30 and 0.70 are **initial values**. They should be tuned looking at Recall and Precision.

The traffic-light counts include the training steps (1-34), so they look better than they would on new data. Judge quality with the test metrics.

## 4. Limits and common problems

| Problem | Cause | Fix |
|---|---|---|
| "No data yet" | The pipeline has not run | `docker compose run --rm pipeline` |
| "No blocks yet" | The pipeline could not reach the Bitcoin API | Check the internet connection and run the pipeline again. The Elliptic part works without it. The error is saved in the run history |
| The dashboard fails to load the models | `model-api` is not ready | Wait for it to be healthy: `docker compose ps` |
| Result looks strange for late time steps | Elliptic is known to change over time (after step 43) | Treat it as low confidence |

The model is trained on **Elliptic Bitcoin data from a past period**, so results on current transactions can be wrong. The tool does not replace a compliance analyst or the tax authority.
