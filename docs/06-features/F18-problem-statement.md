# F18 — Problem statement and relevance

| | |
|---|---|
| **Status** | Planned |
| **Files** | `docs/07-ml-report/report-outline.md` (section 1) |

## Agreed statement (2026-12-10)

**Train models to detect suspicious crypto operations.** *The problem:* an auditor of crypto operations needs a tool
that processes thousands of operations and identifies the potentially suspicious ones, so that the auditor reviews them
next.

Wording rule: Elliptic labels illicit activity, not tax fraud. Use "suspicious operations" and state that tax-specific
patterns cannot be tested with this dataset.

## Goal

Explain the problem and why it matters, so the report starts with who is harmed and what decision the model supports.

## Acceptance criteria

- [x] Problem and user agreed (auditor of crypto operations, review queue).
- [ ] One paragraph in the report: the problem, the user and the decision the prediction supports.
- [ ] Relevance backed by real, cited sources (no invented figures).
- [ ] Cost of each error written in plain words: a missed illicit operation is never reviewed; a false alarm spends
      audit time. Link it to the auditor's daily review capacity.
- [ ] Scope statement: decision support for a human analyst, never an automatic decision.

## How it works

Written in the report outline first, then adapted to the final report. The cost argument feeds F22 (threshold choice).

## Limits and risks

- Sources must be found and checked; do not quote numbers from memory.
- The brief frames ethics around clinical decisions; here the equivalent is decisions about accounts and people.

## Tests

Read by the author; no automatic test.
