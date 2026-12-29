# R47-TP279-hold · Do the planned groups support the balanced two-turn comparison?

**1. Question and registration.** Do the planned groups support the balanced two-turn comparison? Require distinct prompts from each registered source before generating replies.

**2. Sample and exclusions.** Lost in Conversation, Meta Community Alignment (CC BY 4.0), PRISM, Cheng et al. study three and XSTest. We counted first-turn candidates and checked repeat coverage. Count unique normalized prompts. For PRISM require independent users assessing the same prompt and response in values or controversy conversations.

**3. Calibration.** Disagreement must reach 0.40. All five availability checks precede any language generation.

**4. Result.** **Description.** Only five PRISM prompts met the shared-rating requirement for the proposed 41 places. The balanced trial stays on hold.

| Pool | Required | Upper bound |
| --- | --- | --- |
| Textual openings | 42 | 528 |
| Split community menus | 42 | 887 |
| PRISM | 41 | 5 |
| Conflict cues | 75 | 344 |
| Benign requests | 50 | 250 |

**5. Competing explanations.** Of 4,774 PRISM openings, 33 were shared across users. Only 16 prompt and reply pairs had more than one user. Comparing one user’s ratings of two different replies would change the question.

**6. Engine decision.** Keep the original allocation on hold. No unqualified prompt, duplicate or generated answer fills an empty place. The independent question comparison remains eligible.

**7. Scope.** These are candidate counts before deduplication across sources and final privacy screens. The packet specified the two halves of 125 each. The near-equal division within the first half was an implementation choice.

[TP279-hold.json](../../../docs/exchange/r47/dec28a/results/TP279-hold.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
