# ETL brief vs ML brief

The same repository answers two assignments that are graded on different things. Sources: [`Project 1: Build an ETL Pipeline`](../../../infra1/Project%201_%20Build%20an%20ETL%20Pipeline%20(2).pdf) (AI Infrastructures) and [`Master_ML_Final_project.pdf`](Master_ML_Final_project.pdf) (Machine Learning). If this page and a PDF disagree, the PDF wins.

| | **AI Infrastructures: Project 1 (ETL)** | **Machine Learning: final project** |
|---|---|---|
| **Central question** | Can someone else clone the repo, run it and get the same result? | Do you understand the data, the model and its risks? |
| **What is rewarded** | A clear, reproducible, well-documented pipeline. The PDF says the goal is not a big dataset or a clever model | Rigour of the analysis: no leakage, at least 3 models, justified metrics, interpretation and ethics |
| **Model** | **Not part of the project.** Serving a model with FastAPI comes later in the course | The core: a baseline plus at least two compared models |
| **Data** | API or other real source with retries and logs; **more than one source** | Any dataset; analyse distributions, missing values and biases |
| **Data quality** | Deduplicate, normalise, anonymise (GDPR), validate types and ranges | Preprocess without data leakage (correct split, nothing fitted on test) |
| **Architecture** | Medallion mandatory, idempotent load, database in its own container, versioning and a tagged release | Free. The brief asks for no infrastructure |
| **Output** | Dashboard that answers the questions of the problem | Written report plus public presentation with a demo |
| **Grading** | 8 weighted criteria: problem 5 %, extract 15 %, transform 15 %, load 15 %, medallion and versioning 10 %, orchestration and dashboard 10 %, documentation 15 %, presentation 15 % | Official rubric over report and presentation; only the presentation is detailed: communication, results explanation, answers to questions |
| **Team** | Group of 4 or 5 | Individual or group. Everyone must understand all the code and have it running |
| **Dates** | Presentation **16 Dec** (15 min per group). Zip with report and presentation **18 Dec** | Part I 3-10 Dec. Report and presentation: no date in the PDF |
| **Reproducibility test** | They clone the tagged version and follow the README. If it does not run, orchestration and documentation are capped at half marks | Every member has a fully working copy |

## What it means for this repository

- **What scores in ETL and not in ML:** pipeline, medallion layers, containers, versioning, idempotency, the Bitcoin API as second source.
- **What scores in ML and not in ETL:** dataset analysis, third model, validation split, PR-AUC and per-time-step metrics, interpretation, ethics chapter.
- **The model is an extra in ETL.** The FastAPI model can stay, but the ETL report should not depend on it.
- **Two deliveries, two documents.** The ETL memory (PDF, max 30 pages, with screenshots) and the ML report ([outline](../08-ml-report/report-outline.md)) are separate. In the ML report, the architecture takes one page.
