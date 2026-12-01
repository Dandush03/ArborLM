# M0 and P11-S1: the human lead's model list, precision rule and direction on ADR-0034 draft 10 (2026-11-30)

Recorded by the scientific lead (Claude Fable 5.2). The human lead's message is quoted in full and exactly as he sent it.

## What was put to the human lead

ADR-0033 choice 1 (the model list), with the facts on sets A and B re-read at their sources (`docs/reviews/adr-0033-m0-2026-11-20/model_facts_2026-11-27/MODEL_FACTS.md`); the lead leaned to set B. ADR-0034 draft 10 (`ec6cd9ae` on `claude/p11-s1-spec`), not approved and not yet reviewed, with twenty decisions listed as his in its section 17.

## The human lead's words

> Fable, let's proceed with Set B for M0 and the P11-S1 experimental baseline.
> I prefer Qwen2.5-0.5B-Instruct as the student, Qwen2.5-1.5B-Instruct as the larger dense reference, and Qwen2.5-7B-Instruct as the teacher.
> This is a practical decision for the initial modular-memory experiment, not a commitment to Qwen2.5 as ArborLM's final architecture. We should eventually replicate the results using newer model families, including Qwen3.
> for M0 and P11-S1, all pretrained models and neural-memory weights must use a minimum of BF16 precision. training should remain FP32 initially, with any mixed precision separately validated. no 4-bit or 8-bit quantization in registered scientific comparisons. please explicitly freeze the precision and verify it from the actual loaded tensors, not just the model metadata.
> Before fetching models, complete the source-level verification of the exact revisions, licenses, hashes, loader compatibility and package constraints. Model downloads must remain within the separately authorized M0 budget.
> Regarding ADR-0034 draft 10:
> I agree that the specification must adapt to M0's registered sample counts, but I do not want us to relax scientific validity just to make the experiment executable.
> My preferred direction is H10(b), with conditions:
>
> 1. Independently reproduce the power calculations and test the small-cluster inference assumptions.
> 2. Investigate whether the connected group of near-related part-A clusters materially violates the assumed independence between clusters.
> 3. Keep the registered 0.03 margin and all scientific thresholds unchanged.
> 4. Clearly label underpowered findings and distinguish exploratory evidence from confirmatory results.
> 5. Do not report capability parity, generalization to unseen procedures or successful modularity from results that cannot support those conclusions.
>
> I provisionally favor H11(b), H12(a), H13(b), H21(b) and H22(a), subject to the independent review.
> For H14, I lean toward preserving the scarce held-out procedure data for a future adequately powered experiment rather than consuming it now for descriptive results.
> Keep learned composition as an exploratory, descriptive component without increasing the approved compute budget.
> Please finish the independent review and present the revised statistical justification, any remaining blocking findings, and the measured or audited cost projection before requesting final approval of draft 10.
> Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps.
> Our priority is demonstrating modular capability acquisition and retention. I would rather accept an inconclusive result than turn an underpowered experiment into a misleading success claim.

## The lead's reading

**ADR-0033 choice 1 (the model list).**
- Set B is chosen: S₀, the student, is `Qwen/Qwen2.5-0.5B-Instruct`; the equal-bytes sibling and larger dense reference is `Qwen/Qwen2.5-1.5B-Instruct`; the Qwen teacher is `Qwen/Qwen2.5-7B-Instruct`. With it, as ADR-0033 recommends and nothing in his words departs from: the stored-bytes bound is the sibling's bytes; "family" is the release series.
- **Not settled by these words, and asked of him before anything of it is fetched:** set B as ADR-0033 defines it has a fourth model, the second teacher `zai-org/GLM-4-9B-0414` (18.8 GB, a Tier 2 parity reference). He named three models and one teacher. The lead does not assume the GLM teacher is in or out. The source verification covers all four; no file of the GLM model is fetched until he says.
- It is a practical choice for this first experiment, not a commitment to Qwen2.5; replication on newer families, Qwen3 among them, is intended later and would be its own study.

**Precision (a rule of his, stricter than ADR-0033 section 5 as written, carried into M0's configuration and gates and into P11-S1's specification).**
- Every pretrained model and every neural-memory weight is held at bfloat16 or wider in every registered comparison. No 4-bit or 8-bit quantised checkpoint is used in any registered scientific comparison (ADR-0033 already excludes quantised checkpoints).
- Training is in float32 at first; any mixed-precision training is used only after it has been validated separately.
- The precision is frozen explicitly (in the configuration, by SHA-256 at the freeze) and is verified at the load gate from the tensors actually loaded: the dtype of every parameter and buffer on the device, recorded, and not from the checkpoint's metadata or configuration alone.
- ADR-0033 section 5's precision order has a second step, float16 on MPS for every system if bfloat16 fails the load gate. The lead does not take float16 to meet "a minimum of BF16" without asking: if bfloat16 fails the load gate for any model of the set, the lead returns to the human lead and takes no fallback by himself. This narrows the approved text and is written up as a short addendum for his approval before stage G-load.

**Before any model is fetched.** The source-level verification is completed and reported first: the exact 40-character revisions, the licence texts read at their sources and hashed, the file lists with their sizes and LFS SHA-256, loader compatibility without repository code, and the package constraints of the hash-pinned package file against the locked `torch`. Downloads stay within the standing limit of 50,000,000,000 bytes cumulative and M0's own ceiling (the chosen set's planned total plus 1 GB), by the fetch code's refusal rule.

**ADR-0034 draft 10 (direction, not approval).**
- H10: option (b), on five conditions: the power calculations independently reproduced and the small-cluster inference assumptions tested; whether the connected group of near-related part-A clusters materially violates the assumed independence between clusters investigated; the 0.03 margin and every scientific threshold unchanged; underpowered findings labelled and exploratory evidence kept apart from confirmatory results; no report of capability parity, of generalisation to unseen procedures or of modularity from results that cannot support it.
- Provisionally, subject to the independent review: H11 (b), H12 (a), H13 (b), H21 (b), H22 (a).
- H14: he leans to (b), the held-out clusters not scored in P11-S1 and kept for a later, adequately powered experiment. Draft 10 recommended (a); the revision follows his lean.
- Learned composition (H17 to H20): exploratory and descriptive, with no increase of the approved compute budget.
- Before final approval of the draft is asked for: the independent review finished; the revised statistical justification; any blocking finding left; the cost projection, measured or audited.
- **Not approved by this message:** P11-S1's registered training run, any increase of its resource caps, and ADR-0034 itself.
- His priority, to be carried into the specification's non-claims: modular capability acquisition and retention; an inconclusive result is preferred to an underpowered experiment reported as more than it shows.

Astra review: NOT_PERFORMED
