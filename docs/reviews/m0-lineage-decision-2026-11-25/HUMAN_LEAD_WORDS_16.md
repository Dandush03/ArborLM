# M0: the human lead fixes the margins δ_e (ADR-0033 choice 3), recorded 2026-11-30

Recorded by the scientific lead (Claude Fable 5.2). The human lead's words are quoted exactly.

## What was put to the human lead

After he had decided that the margins are fixed before any model scores any item (choice 3, option (a); `HUMAN_LEAD_WORDS_15.md`), the lead put the values to him with the registered grid {0.02, 0.03, 0.05}: 0.02 is the strictest and by ADR-0033's own arithmetic is not reachable at the planned pool sizes whatever the data; 0.03 is reachable for the public sets under ordinary conditions and not for the private sets at the cluster counts registered; 0.05 is the most reachable and the loosest claim. The lead recommended 0.03 for every evaluation: one number, set before any score exists. M0 reports all three values of the grid either way.

The question asked: "Do you want 0.03 as the margin for every evaluation (my recommendation), or do you want to discuss the values?"

## The human lead's words

> Yes, 0.03 for all

## The lead's reading

- δ_e = 0.03 for every evaluation of the registered domain list: the private R1, R2, M1 and C1 and the public L1, K1 and K2, each part alike.
- It is fixed before stage R1: no model has scored any M0 item, no model has been downloaded and the model list is not yet chosen.
- M0 still reports the cap flag and the required sizes at every value of the registered grid {0.02, 0.03, 0.05}, as ADR-0033 section 9.4 has it. The grid is unchanged.
- At the registered cluster counts the private parts will most likely read NOT EVALUABLE (UNDERPOWERED) at 0.03; that reading is ADR-0032's rule applied as written and is not PARITY. The margin is not to be changed after a score exists (ADR-0033 section 14).
- Nothing else of ADR-0033 section 16 is decided by these words: the model list (choice 1), the band (9), the budget ceilings (5), the system message (13) and every other number of section 14 remain his.

Astra review: NOT_PERFORMED
