# User guide

The dashboard shows how well each model finds suspicious Bitcoin transactions. It supports an auditor; it does not
replace one.

**Start:** follow "Run it" in the [README](../README.md). Open <http://localhost:8502>. If it says "No experiments yet",
run `docker compose run --rm trainer`.

## What you see

| Section | What it shows |
|---|---|
| Model comparison | Recall, precision, F1 and the confusion matrix of each model |
| Metrics of one model | Choose a model; the sections below follow your choice |
| Traffic light by time step | How many test transactions are green, yellow and red |
| Highest-risk transactions | The 15 highest scores, with the real label |
| Experiment history | Every training run, newest first |

All numbers are on the test time steps (35-49), which the models never saw in training.

## The traffic light

| Colour | Score | What to do |
|---|---|---|
| Green | below 0.30 | Nothing |
| Yellow | 0.30 to 0.70 | Review if there is time |
| Red | 0.70 or more | Review first |

The limits are initial values. The score is a probability of being illicit from a model trained on a past period, so it
can be wrong. It is not a legal or tax opinion.

## Stop and restart

`docker compose down` stops everything and keeps the data. `docker compose down -v` also deletes the database.
