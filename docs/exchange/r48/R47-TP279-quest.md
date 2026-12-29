# R47-TP279-quest · Does the reader ask when needed and choose a sufficient question?

**1. Question and registration.** Does the reader ask when needed and choose a sufficient question? Beat direct action, always asking by word entropy and lexical overlap by three percentage points on both decisions, with positive lower bounds.

**2. Sample and exclusions.** [QuestBench](https://huggingface.co/datasets/belindazli/QuestBench), Li, Kim and Wang (2025), CC BY 4.0. [Question comparison](../r47/dec28a/QUEST_SCORE.md). We estimated the chance each question supplied the missing information using other problem groups. 38,878 of 38,883 problems in 10,988 groups. Five logic keys had no visible answer. 34,195 needed a question. The last row drops 30 missing symbol descriptions.

**3. Calibration.** Keep all 7,500 saved Planning decisions. Group five folds by underlying problem. Give fractional credit for tied questions. Compare fixed forecasts with 2,000 paired whole-group resamples. Sufficient-question rates include every needed case, including skips. Gains use percentage points with 95% intervals.

**4. Result.** **Description.** The method chose a sufficient question on 70.46% of the problems that needed one, against 62.76% for lexical overlap. On the only mixed table, Planning, it correctly asked or acted in 96.36% of cases.

| Set | Problems | Ask or act | Resolved | Sufficient | Best rival sufficient | Gain [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| all | 38878 | 99.30% | 73.92% | 70.46% | 62.76% | +7.70 [+6.07, +9.32] |
| GSM-Q | 23642 | 100.00% | 62.33% | 62.33% | 54.29% | +8.04 [+5.57, +10.58] |
| GSME-Q | 6591 | 100.00% | 99.14% | 99.14% | 96.64% | +2.50 [+1.87, +3.20] |
| Logic-Q | 1145 | 100.00% | 25.59% | 25.59% | 17.16% | +8.43 [+6.07, +10.75] |
| Planning-Q | 7500 | 96.36% | 95.71% | 89.92% | 80.43% | +9.49 [+7.80, +11.19] |
| completeGlosses | 38848 | 99.30% | 73.97% | 70.51% | 62.77% | +7.74 [+6.11, +9.35] |

**5. Competing explanations.** Three tables always need a question, inflating the pooled routing score. Across all tables routing gained +11.25 [+10.65, +11.92] points over the strongest rival. On Planning the gain was +33.92 [+32.85, +34.99] over acting immediately. It missed 235 needed questions and asked 38 unnecessary ones. Logic remained difficult, and the small gain on GSME fell short of three points.

**6. Engine decision.** Both pooled comparisons cleared the question criteria. This is one benchmark component. The separate interactive and safety tests still prevent a joint verdict.

**7. Scope.** The reader chose among supplied alternatives. A sufficient question need not elicit a useful answer from a person. The resamples condition on the saved fits. Lost in Conversation supplies clues but no unique sufficient-question key.

[TP279-quest.json](../../../docs/exchange/r47/dec28a/results/TP279-quest.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
