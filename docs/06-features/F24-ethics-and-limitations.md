# F24 — Ethics and limitations chapter

| | |
|---|---|
| **Status** | Planned |
| **Files** | `docs/07-ml-report/report-outline.md` (section 7), `README.md` |

## Goal

Discuss privacy, bias and the risks of acting on a prediction (component 7). The brief speaks of clinical decisions;
here the equivalent is a decision about a person or an account.

## Acceptance criteria

- [ ] Privacy: what the project stores and does not store; re-identification risk of a public graph.
- [ ] Bias: imbalance, label source, drift, who pays for a false positive.
- [ ] Risk of acting on a score: human in the loop, role of the yellow zone.
- [ ] GDPR (automated decisions) and EU AI Act checked against the official text before citing articles.
- [ ] *Optional, only if time allows:* human review stored in the database (an analyst marks a transaction "confirmed"
      or "false alarm"), to show in the product that the model supports a decision and does not make it. Otherwise it is
      described, not built.
- [ ] Responsible use: drift monitoring, retraining, review and appeal, no use outside the trained network and period.

## How it works

A standalone chapter in the report, summarised in the README "What breaks" section.

## Limits and risks

- Legal references must be verified; this page is not legal advice.

## Tests

Read-through; check each cited article against its source.
