# TP274 · Which questions would resolve an underspecified problem?

**Spark CPU · QuestBench binding only · December 28, 2026**

The [external benchmark](SOURCES.md) needs a reliable distinction between a question one may ask and a question sufficient to resolve a problem. This binding checks the distinction before any predictor sees the tasks. It supplies no study credit or evidence about what people prefer. The [first-reply experiment](SMALL_RATINGS.md) retains its own outcomes and decision rules.

## Inputs and separation

Use the four original CSV files in the verified B4 release on Spark. The [source](https://huggingface.co/datasets/belindazli/QuestBench/tree/5fab3a39f29e9d47a3647d72b9f4bf3182e9c1c4) is Li, Kim and Wang (2025), QuestBench, [arXiv 2503.22674](https://arxiv.org/abs/2503.22674), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the provider notices. Changes here include field projection, normalization, sorting, eligibility checks and grouping. Keep all inputs, question lists, answers and per-item derivations on Spark.

| Table | Visible problem | Candidate set | Separate answer key |
| --- | --- | --- | --- |
| GSM-Q and GSME-Q | Rewritten Problem | Possible Questions | GT Question and any supplied Rewritten Problem Answer |
| Logic-Q | Known true and false facts, rules and goal | all_valid_qs | gt_qs |
| Planning-Q | Conditions and goals | all_valid_qs | gt_qs |

Never supply the full solution, held value, depth, derivations or answer-key fields to a predictor. In the symbolic tables, all_qs includes questions that cannot be asked. Use only the eligible options. For the arithmetic tables, keep Question ID for grouping only. Link equal arithmetic IDs, including across variants, and identical normalized problems within a domain into connected groups. Grouping affects uncertainty, never the candidate scores.

## Checks before prediction

Normalize only Unicode composition and whitespace for matching. Keep case and punctuation. Sort the visible choices deterministically without the label. Require two or more distinct choices. Reject empty or duplicate choices, a missing key, structured joint requirements, an unmatched alternative or an ambiguous mapping. Retain all sufficient alternatives. Do not select a single convenient answer. In arithmetic tasks a nonempty secondary answer field must map completely into the same menu. If it does not, quarantine the item for a field-definition review. Do not reinterpret a numerical solution as the missing question. Count separately tasks where every option is sufficient.

The binding reads the complete inventory, counts checks by table, and keeps independent digests for visible menus, answer mappings and grouping. Require exact row counts and unchanged source pins. The local audit on Spark must reproduce those digests after the worker exits. Withhold any panel whose labels cannot be verified. Keep results private until the applicable source and reporting boundaries are verified.

Before a subsequent comparison, freeze the predictor and contrast in their own plan. For a single-question evaluator, a hit is selection of any one of the individually sufficient questions. Award ties uniformly over maximal scores. For each task the uniform-selection rival is the number of sufficient options divided by the menu size. A joint set requiring several questions would need a different experiment. No reader, fit, evaluation of a model or change to a primary decision is part of this binding.
