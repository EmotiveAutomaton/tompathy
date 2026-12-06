# R41-TP156-TP141-negotiation · Do readings predict partner ratings better than word count?

**1. Question and prediction.** Do readings predict partner ratings better than word count? Fit the plain predictor on exactly the original training folds and pair the prediction differences in the bootstrap.

**2. Source and size.** Class P. CaSiNo negotiations. 11,919 turns, 2,060 dialogue roles in 1,030 bargains.

**3. Registered quantities.**

| Target | Reading | Reading skill | Plain skill | Difference | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- |
| Partner's liking | topics | 0.214254 | -0.01398344 | 0.2282374 | 0.1639323 | 0.2877388 |
| Partner's liking | extra | 0.194358 | -0.01398344 | 0.2083414 | 0.1480157 | 0.2704093 |
| Partner's liking | both | 0.2285211 | -0.01398344 | 0.2425045 | 0.1783174 | 0.3045361 |
| Partner's satisfaction | topics | 0.1434427 | 0.03791502 | 0.1055277 | 0.05492407 | 0.1545384 |
| Partner's satisfaction | extra | 0.1290916 | 0.03791502 | 0.09117657 | 0.03652102 | 0.1444194 |
| Partner's satisfaction | both | 0.1297025 | 0.03791502 | 0.09178748 | 0.03781169 | 0.1424532 |

**4. Verdict.** **descriptive.** 6 of six intervals cleared zero in favor of the reading.

**5. Limit.** Role mean of log word count per ordinary turn. The saved negotiation passes supply no paired B pleasantness and unpleasantness ratings. Original five dialogue-role folds and role bootstrap. Repeat speakers across bargains cannot be identified, and a partner can appear in another fold. The parent comparison is TP141-negotiation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-negotiation.json](../../../docs/exchange/r41/block-38/results/TP156-TP141-negotiation.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
