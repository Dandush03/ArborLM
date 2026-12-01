# P11: the human lead approves the description-only supply test (2026-12-01)

Recorded by the scientific lead (Claude Fable 5.2). The human lead's words are quoted exactly.

## What was put to the human lead

ADR-0037 draft 2 (`e3a959ad` on `claude/p11-procedure-set`; not approved; its new figures not yet reproduced), whose first step is a supply test that can be approved on its own (its "stage −1"): four authors each write 24 one-paragraph procedure descriptions, 96 in all, with no generator, item or code, blind to each other and to M0; two auditors on different models, blind to each other, judge every pair for unrelatedness, against each other and against M0's 30 groups, doubt counting as related; the protocol, the criterion, the briefs and the counting script fixed and hashed beforehand; the decision rule read once: agreement too low, the screen is not reliable and the count is not read; fewer than 40 survivors, do not build at 40; 40 to 48, returns to him with the lead recommending not to build; 49 or more, supply is not ruled out and the first batch may be put to him separately; about 80 agent-hours as an assumption; no machine time, no model, no download; the descriptions are not lineages and writing them does not start the set. The lead recommended approving the supply test alone and deciding whether to build only after it.

The question asked: "Do you approve the description-only supply test on its own as the first step (my recommendation), or do you want to discuss it?"

## The human lead's words

> Approve supply test

## The lead's reading

- The supply test of ADR-0037 draft 2, stage −1, is approved to run, with its numbers as drafted: 96 descriptions from four authors; two auditors blind to each other; Cohen's kappa of at least 0.60 for the screen to be read; the bands at 40 and 49.
- **ADR-0037 itself is not approved.** No lineage, generator, item or code of the set is written. Building the set is a separate decision after the test's result is reported to him.
- Before any description is written, the protocol package (protocol, criterion, author and auditor briefs, the statements of M0's clusters, the counting script with its tests) is fixed, checked by an independent context and hashed in a commit. The decision rule is applied once, by the hashed script.
- No machine run on a model, download or training is authorised by these words.

Astra review: NOT_PERFORMED
