# Report outline

Skeleton of the written report. It follows the seven components of the
[brief](../00-main-requirement/ml-final-project-brief.md), so a reader can check the rubric line by line. The detail of each
section lives in its feature page; this page only fixes the order.

**Rule:** a number goes into the report only if code in this repository computed it.

| Section | Content | Feature |
|---|---|---|
| Summary | The problem, the best model and an honest result | F25 |
| 1 The problem | The auditor, why it matters (cited sources), cost of a missed illicit operation vs a false alarm | [F18](../06-features/F18-problem-statement.md) |
| 2 Dataset analysis | Variables, distributions, missing values, class balance per time step, biases | [F19](../06-features/F19-dataset-analysis.md) |
| 3 Preprocessing | Time split (train, validation, test) and the leakage checklist | [F20](../06-features/F20-leakage-safe-preprocessing.md) |
| 4 Models | Baseline, logistic regression, random forest, a third model; one comparison table | [F21](../06-features/F21-third-model.md) |
| 5 Evaluation | Why recall, precision and PR-AUC; threshold choice; results per time step | [F22](../06-features/F22-evaluation.md) |
| 6 Interpretation | Variables that matter, three explained cases, limits | [F23](../06-features/F23-interpretation.md) |
| 7 Ethics and limits | Privacy, bias, risk of acting on a score, GDPR and EU AI Act | [F24](../06-features/F24-ethics-and-limitations.md) |
| 8 Product | One page: the Docker app and the dashboard (architecture in [01](../01-project-structure.md)) | F05 |
| 9 Conclusions | What works, what does not, future work | F25 |
| References | Weber et al. (2019) and every source used in sections 1 and 7 | |

## Presentation

The dashboard is the live demo. Prepare answers for: why not accuracy, why a time split, why this threshold, what the
model misses, what happens after step 43, and what should not be done with it.
