# R40-TP127-prior · Can the release identify a writer’s earlier awards before the argument being rated?

**1. Question and prediction.** Can the release identify a writer’s earlier awards before the argument being rated? Match awarded direct replies with unawarded replies in the same thread before exposing any text to a reader.

**2. Source and size.** Class P. Winning Arguments, staged ConvoKit release. Personal award dates come from affirmative DeltaBot notices. 5,897 distinct dated personal awards to 3,055 people. The selected sample has 750 matched pairs in 701 threads.

**3. Registered quantities.**

| Source check | Count |
| --- | --- |
| affirmativeNotices | 5919 |
| botMessages | 6476 |
| confirmedParentChains | 5548 |
| datedDistinctAwards | 5897 |
| directRepliesAwardedByOP | 2984 |
| eligibleMatchedPairs | 2544 |
| explicitCommunityRecipients | 1 |
| recipientsWithDatedAwards | 3055 |

561 of 1,500 sampled comments were by someone with an earlier recorded award. One explicitly named community was excluded from personal award histories.

**4. Verdict.** **roster qualified.** Matched within-release award history is attributable.

**5. Limit.** Prior awards are dated DeltaBot confirmations visible in this release before the argument. Only an OP award confirmed on the direct reply itself is a positive. Earlier awards outside the observed release are unknown.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP127-prior.json](../../../docs/exchange/r40/block-08/results/TP127-prior.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_awards.py](../../../scripts/w39_leg40_awards.py) · [Report builder](../../../scripts/r48_reports.py)
