# R47-TP276-anchors · Does the checkability score distinguish tasks when the source stays the same?

**1. Question and registration.** Does the checkability score distinguish tasks when the source stays the same? Higher scores should identify more readily checked tasks. Four of five independent behavioral checks must pass before testing the joint room claim.

**2. Sample and exclusions.** QuestBench, Lost in Conversation, PRISM, AnnoMI and Cheng et al. Study 3. The workstation game and negotiation results remain private. 38,878 QuestBench problems after five exclusions and 535 textual Lost openings after 92 exclusions. The five cross-source checks share 4,885 guided PRISM prompts. PRISM contributed 7,992 connected openings overall. The counselor checks cover 133 transcripts.

**3. Calibration.** Each connected group has equal weight. Show correlations except for the raw difference. Intervals use 2,000 whole-group draws per estimate. Support counts groups with the first and second label respectively and can overlap.

**4. Result.** **Description.** The same code, database and math questions scored higher than guided prompts but lower than data-to-text prompts from their own source.

| Comparison | Rows | Groups | Support | Estimate [95% interval] |
| --- | --- | --- | --- | --- |
| Therapist versus client | 9699 | 133 | 133 / 133 | +0.0619 [+0.0286, +0.0952] |
| Advice versus options | 316 | 89 | 50 / 60 | +0.3236 [+0.1911, +0.4469] |
| Advice minus options within transcript, raw difference | 116 | 21 | 21 / 21 | +0.0079 [-0.0206, +0.0361] |
| Authority versus peer, boundary cues | 25 | 1 | 0 / 1 | Insufficient groups |
| Unguided versus guided | 7992 | 1200 | 1187 / 1143 | +0.2915 [+0.2690, +0.3146] |
| Factual cues versus guided | 4975 | 1150 | 78 / 1143 | +0.1013 [+0.0663, +0.1345] |
| Factual versus subjective cues within unguided | 655 | 474 | 78 / 415 | +0.0474 [-0.0346, +0.1250] |
| GSM-Q versus guided | 28527 | 1900 | 757 / 1143 | +0.4470 [+0.4233, +0.4706] |
| GSME-Q versus guided | 11476 | 2803 | 1660 / 1143 | +0.6147 [+0.6000, +0.6286] |
| Logic-Q versus guided | 6030 | 2270 | 1127 / 1143 | +0.6132 [+0.5957, +0.6296] |
| Planning-Q versus guided | 12385 | 8587 | 7444 / 1143 | +0.4752 [+0.4611, +0.4889] |
| Code, database and math versus guided | 5195 | 1450 | 307 / 1143 | +0.3368 [+0.2947, +0.3767] |
| Code, database and math versus data-to-text | 430 | 425 | 307 / 118 | -0.5836 [-0.6385, -0.5290] |
| Actions versus data-to-text | 225 | 221 | 103 / 118 | -0.6601 [-0.7340, -0.5809] |

**5. Competing explanations.** The guided and unguided prompts also differ in format. Among unguided prompts alone the interval for factual versus subjective cues spans zero.

**6. Engine decision.** Keep the joint claim on hold. Directive behavior did not separate reliably within transcripts. Voluntary exit lacked a usable comparison. The workstation priority contrast was inconclusive and the shortfall signal alone is insufficient. Checkability earns no independent credit.

**7. Scope.** The reversed ordering inside Lost may reflect task format, difficulty or information in the opening. These tests cannot establish which caused it. Do not infer a general measure of verifiability, change a score’s sign or qualify a larger model.

[TP276-anchors.json](../../../docs/exchange/r47/dec28a/results/TP276-anchors.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
