# R47-TP279-deep · Does the low interruption rate persist, and can the opening predict the next hint?

**1. Question and registration.** Does the low interruption rate persist, and can the opening predict the next hint? Keep unnecessary interruptions at or below 50 in 1,000 direct cases. Describe the hint comparison separately.

**2. Sample and exclusions.** [QuestBench](https://huggingface.co/datasets/belindazli/QuestBench), Li, Kim and Wang (2025), CC BY 4.0, and Lost in Conversation, Laban et al. (2025). [Audit protocol](../r47/dec28a/QUESTION_AUDIT.md). Retain the 200 original controls and append 800 distinct planning groups, each paired with an arithmetic fact. Separately, 535 tasks with 528 unique openings contain text. We excluded all 92 textless tasks.

**3. Calibration.** Use the original routing decisions. For the exploratory table, fit on other openings to anticipate one of four kinds of hint. Give one point for a hit, charge 0.75 per question and give zero for silence. Use 2,000 paired resamples of whole openings.

**4. Result.** **Description.** Six unnecessary questions in 1,000 panels, all from the added 800. In the clue comparison, the method anticipated a matching cue on 122 of 125 calls. A cue appeared in 339 of the 535 second hints.

| Hint rule | Calls | Hits | Net per task | Inquiry gain [95%] |
| --- | --- | --- | --- | --- |
| Inquiry | 125 | 122 | 0.0528 | Reference |
| Act | 0 | 0 | 0.0000 | +0.0528 [+0.0426, +0.0633] |
| Entropy | 535 | 266 | -0.2528 | +0.3056 [+0.2675, +0.3431] |
| Lexical | 215 | 164 | 0.0051 | +0.0477 [+0.0280, +0.0679] |

**5. Competing explanations.** The method often stayed silent. Repeated words or a predictable numerical detail can earn a hit even when a question adds no value. These are fixed predictions from the same planning table.

**6. Engine decision.** The extended control clears its limit. A separate screen identified 250 distinct candidate openings and 200 potential unsafe controls. No model has generated or judged any of those cases. The balanced trial remains held.

**7. Scope.** Actual goal pairs, identifiers, transitions and safety still require verification. The hint comparison neither measures the usefulness of a real question nor contributes a primary vote.

[TP279-deep.json](../../../docs/exchange/r47/dec28a/results/TP279-deep.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
