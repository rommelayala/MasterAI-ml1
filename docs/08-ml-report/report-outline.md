# ML report: outline and working notes

Skeleton of the written report for the [ML final project](../00-assignment/ml-final-project-brief.md). It follows the seven components of the brief, in the same order, so a reader can check the rubric line by line.

**Rules for this page**

- Only write a number here after it was computed by code in this repository. Numbers marked `(existing)` come from `model/registry/*/metadata.json` (trained 2026-12-08). Anything marked `TODO` has not been measured yet.
- Each section lists: what we can already say, what is missing, and the feature that closes the gap ([roadmap](../05-roadmap.md)).
- The final report is a separate document built from this outline. This page is the working version.

---

## 0. Title and summary

*Lintern Cripto Operations: detecting illicit Bitcoin transactions with machine learning.* Two or three sentences with the problem, the data, the best model and the honest result. `TODO` once component 4 and 5 are done.

## 1. The problem and its relevance  (F18)

**Already have**
- Crypto users and small platforms cannot tell which transactions look suspicious.
- Target: classify a labelled Bitcoin transaction as illicit (1) or licit (0); output a probability and a traffic light.

**Missing**
- Why it matters in numbers or sources (money laundering, regulation). Cite real sources; do not invent figures.
- Who uses the prediction and what they do with it: this decides the cost of each error (see section 5).
- Scope statement: this is decision support, not an automatic decision.

## 2. Dataset analysis  (F19)

Dataset: Elliptic Bitcoin dataset (Weber et al., 2019). 203,769 transactions, 234,355 edges, 49 time steps, 165 anonymous variables (93 local + 72 aggregated from one-hop neighbours) plus the time step, which is kept apart. Labels: 4,545 illicit, 42,019 licit, 157,205 unknown. See [data docs](../02-data.md) and the [dataset card](../03-elliptic-dataset-card.md).

**Already have**: file structure, label counts, the fact that only 22.9% is labelled and about 10% of those are illicit.

**Missing** (each item becomes a figure or table in the notebook)
- Variables: what the groups are, scale, which are binary or constant. They are anonymous, so say so and do not invent meanings.
- Distributions: skewness, outliers, a few representative variables per group.
- **Missing values:** count them per column. `TODO: verify`; do not state "there are none" before checking.
- Class balance overall and **per time step** (illicit share over time).
- Duplicates and constant columns.
- **Potential biases**, to analyse and write down:
  - *Label selection bias:* 77% unknown. Labelled transactions may not look like the unlabelled ones.
  - *Label source:* labels come from Elliptic's own heuristics and entity lists, not from court outcomes.
  - *Temporal shift:* behaviour changes over time (README mentions a drop after step 43).
  - *Graph leakage:* the 72 aggregated variables use neighbours; check they do not use information from the future.
  - *Anonymity:* the variables cannot be audited for proxies of protected groups.

## 3. Preprocessing and data leakage  (F20)

**Already have**
- `unknown` rows are dropped, not treated as licit.
- **Temporal split**, never random: steps 1-34 train (29,894 rows), steps 35-49 test (16,670 rows) (existing).
- `StandardScaler` is inside the scikit-learn pipeline of the logistic regression, so it is fitted on train only (existing, `model/app/train.py`).
- Statistics used for the reasons (`mean`, `std`) are computed on train only (existing).

**Missing**
- A **validation set** (for example steps 1-24 fit, 25-34 validate, 35-49 final test) so that threshold and hyper-parameters are chosen without touching the test set. Today there is none.
- A written **leakage checklist**: split before any fitting, scaler on train only, no label-derived variables, time order respected, no tuning on test, duplicates across the split.
- Note that the gold layer scores train rows too, so the dashboard counts are optimistic; only test metrics count (already in README "What breaks").
- Remove the duplicated cleaning rule (`model/app/data.py` vs `pipeline/etl/transform.py`) or document it as a known risk.

## 4. Model development  (F21)

**Already have** (existing, threshold 0.5, test steps 35-49, 1,083 illicit of 16,670)

| Version | Model | Recall | Precision | F1 |
|---|---|---|---|---|
| `v1-logistic-regression` | Standardised logistic regression, balanced classes (baseline) | 0.8772 | 0.1833 | 0.3032 |
| `v2-random-forest` | Random forest, 200 trees, balanced classes | 0.6934 | 0.9869 | 0.8145 |

**Missing**
- **A third model** (required). Candidates, all in scikit-learn so the registry and API need no new service: gradient boosting (`HistGradientBoostingClassifier`) is the natural third; an MLP or a linear SVM are alternatives. Decide in the feature page.
- A **trivial baseline** (always licit) to show what accuracy hides.
- Hyper-parameter search on the validation set, with the search space written down.
- A comparison table with the same split and seed for every model, and a sentence on why each model was chosen.

## 5. Evaluation and metric justification  (F22)

**Already have**: recall, precision, F1 and the confusion matrix; the argument that accuracy is misleading (a model that always says licit scores about 90%).

**Missing**
- **PR-AUC** (main threshold-free metric for rare positives) and ROC-AUC as a secondary one.
- Metrics **per time step** to show the degradation after step 43.
- **Threshold choice** on the validation set, linked to a cost argument: a missed illicit transaction vs a false alarm that burdens a legitimate user. Explain it in plain words.
- Link the metric to the traffic light: how many red, yellow and green on the test set, and the precision of each colour.
- Uncertainty: repeat with several seeds, or bootstrap, for the models that use randomness.

## 6. Interpretation and limitations  (F23)

**Already have**: global importance for both models; "reasons" per transaction (importance x how unusual the value is); a list of known limits in the README.

**Missing**
- **Permutation importance on the test set** for every model, so the models can be compared on the same scale. Impurity importance of a random forest is biased toward high-cardinality variables, and logistic coefficients are on another scale.
- **SHAP** (or an equivalent) for at least the best model: global summary plus two or three individual cases (one true positive, one false negative, one false positive).
- A group-level reading: do local or aggregated variables matter more? That is interpretable even with anonymous names.
- Limits written plainly: anonymous variables, temporal shift, 23% labelled, the model describes correlation in one network and period.

## 7. Ethics and limitations  (F24)

Write this section as its own chapter. The brief talks about clinical decisions; the equivalent here is **a decision about a person or an account**.

- **Privacy:** the data is public and hashed; still, the graph can in principle be linked to real entities by outside information. Say what the project does not do (no addresses, no identity).
- **Bias:** class imbalance, label source, temporal drift, geographic and entity blindness (no information on who is behind a transaction). Who pays for a false positive?
- **Risk of acting on a prediction:** freezing funds or reporting a user on a score is harmful if wrong. Position: the output supports a human analyst, it never decides alone; the yellow zone exists for that reason.
- **Regulatory frame:** GDPR (automated decisions, Art. 22) and the EU AI Act. Check the exact text before citing articles.
- **Responsible use:** monitoring for drift, retraining policy, appeal and review process, no use outside the Bitcoin network and period it was trained on.
- **AI tools used:** Claude Code for scaffolding and tests; all code run and reviewed by the author (as in the README).

## 8. Product and architecture (short)

One page: the dockerized medallion pipeline that serves the model. Reuse the [flow](../07-technical-docs/01-flow-diagram.md) and [sequence](../07-technical-docs/02-sequence-diagram.md) diagrams. The ML brief asks for a *product*, so this is where the dashboard and the API are shown.

## 9. Conclusions and future work

Honest summary of results and what does not work. Ideas that already exist: SMOTE and class balancing (F13), external validation with a second dataset (F14), plain-language explanations (F15).

## References

- Weber, M. et al. (2019). *Anti-money laundering in Bitcoin: Experimenting with graph convolutional networks for financial forensics.* KDD '19 Workshop on Anomaly Detection in Finance. BibTeX in the [dataset card](../03-elliptic-dataset-card.md).
- Add every source used for the relevance and ethics sections.

## Presentation (rubric)

| Criterion | How to prepare |
|---|---|
| Communication and slide design | One idea per slide; the live demo is the dashboard; rehearse the timing |
| Results explanation | Explain recall vs precision with the two models side by side; a non-technical classmate must follow |
| Answers to questions | Prepare answers for: why not accuracy, why a time split, why this threshold, what the model misses, what happens after step 43, what is not ethical to do with it |
