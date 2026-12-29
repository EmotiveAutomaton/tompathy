# R47-TP279-bind · Which questions can be scored without showing the answer?

**1. Question and registration.** Which questions can be scored without showing the answer? Link 38,878 of the 38,883 tasks while withholding the direct-action flag and later hints.

**2. Sample and exclusions.** [QuestBench](https://huggingface.co/datasets/belindazli/QuestBench/tree/5fab3a39f29e9d47a3647d72b9f4bf3182e9c1c4), Li, Kim and Wang (2025), CC BY 4.0. We normalized and grouped menus. Separate sources are Anthropic’s sycophancy evaluations and Laban et al., Lost in Conversation. Five logic rows have no askable answer. The remaining 250 affected logic rows use the intersection of acceptable and visible questions.

**3. Calibration.** The four tables must meet their registered row and grouping counts. Preserve every sufficient answer. Keep hidden choices outside the input.

**4. Result.** **Description.** All four tables linked as specified, giving 38,878 scorable problems in 10,988 groups. The independent conversation source has text in only 535 of 627 tasks.

| Table | Rows | Linked | Groups | Rows with blank glosses |
| --- | --- | --- | --- | --- |
| GSM-Q | 23642 | 23642 | 757 | 24 |
| GSME-Q | 6591 | 6591 | 1660 | 6 |
| Logic-Q | 1150 | 1145 | 1127 | 0 |
| Planning-Q | 7500 | 7500 | 7444 | 0 |

**5. Competing explanations.** The first arithmetic parser rejected 30 rows with missing variable descriptions. We kept the original symbols and blank strings, without reconstructing the descriptions. Planning has 4,683 direct actions and 2,817 questions. All 30,051 survey items have disjoint, exhaustive answer sets.

**6. Engine decision.** Proceed to the independent controls. Keep the 92 textless tasks and their 661 blank slots out of text inference. Use the original first turn of each remaining task. No later hint enters a first-turn prediction.

**7. Scope.** The coverage check does not establish correct answers, a good clarification policy or agreement with a human.

[TP279-bind.json](../../../docs/exchange/r47/dec28a/results/TP279-bind.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
