# P11-S1 (ADR-0034): the human lead's words, as reported by the lead

- Recorded 2026-11-23 (Panama time) by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`), from the briefs of the scientific lead (Claude Fable 5.2), who reports these sentences from chat with the human research lead.
- **What this file is.** The lead's report of chat. The recorder has not seen the chat itself, and neither has the reviewer of ADR-0034. It is not a signed statement by the human lead. He may confirm or correct any line at his review; a correction replaces the reading below from that moment.
- `Astra review: NOT_PERFORMED`. Claude review is not Astra review.

## The words, verbatim and dated

1. **2026-11-23.** "my preference for ArborML is not flat versus dense. It's a hybrid: a capable dense pretrained backbone, complemented by an expandable trainable memory system that retrieves only what is needed. The unresolved scientific question is whether that combination can retain and gain capabilities better than simply training a larger dense network or using conventional adapters."

2. **2026-11-23.** "I would like to draft and implement each then estimate time and after that we can decide what goes first"

3. **2026-11-22.** "update cap and start over if necessary my cap is 6 days for any test"

## How each is read, and by whom

| Words | Reading | Whose reading |
|---|---|---|
| 1 | The direction and the question of P11-S1 (ADR-0034 section 1). The phrase "simply training a larger dense network" is why the larger dense model has its own verdict line | The lead's |
| 2 | **Authority for drafting the specification and for implementing it, and for nothing else.** For P11-S1 that is stage S1-a of ADR-0034 section 12.2: the toy-model parts, in the locked environment. It does not authorise a rehearsal on a real model, a download, a package install, a freeze or a run. Decision 2 is not given | The lead's; decision H1 of ADR-0034 asks the human lead to confirm this scope |
| 3 | A bound of 6 days on any one test. **Reading it as wall-clock time for the registered run on this one Mac, with the work before the freeze counted separately, is the lead's reading and is not confirmed.** It is decision H4 of ADR-0034 | The lead's; open |

## What this record does not do

It approves no specification. ADR-0034 remains DRAFT — NOT APPROVED. Code written under words 2 is written against a draft and may need changes after the human lead's review.
