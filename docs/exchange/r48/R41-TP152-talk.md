# R41-TP152-talk · Does a speaker’s own tag history predict later messages across dates?

**1. Question and prediction.** Does a speaker’s own tag history predict later messages across dates? Compare ten-message stretches with another speaker and with the community writing on the same dates.

**2. Source and size.** Class P. ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0. 351 eligible speakers, 113,568 dated messages; 35,306 speakers in the dated source.

**3. Registered quantities.**

| Comparison | Gain | Writer 95% lower | Writer 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| own_minus_stranger | 0.6207837 | 0.5834312 | 0.6632318 | 0.023 | 5 | 200 | met |
| own_minus_community | 0.2709892 | 0.2250041 | 0.3322631 | 0.019 | 0 | 200 | met |
| adds_to_last | 0.4581407 | 0.4026991 | 0.5135186 | unavailable | 0 | 200 | descriptive |
| returns_to_own growth | -0.08069775 | -0.3444195 | 0.2276719 | unavailable | 0 | 200 | descriptive |
| returns_to_own first_step | 0.02029322 | 0.01673789 | 0.02432528 | unavailable | 0 | 200 | descriptive |
| drifts growth | -0.08069775 | -0.3444195 | 0.2276719 | unavailable | 0 | 200 | descriptive |
| drifts first_step | 0.02029322 | 0.01673789 | 0.02432528 | unavailable | 0 | 200 | descriptive |

**4. Verdict.** **both primary forecast comparisons met.** Own history gained 0.6208 over another speaker and 0.2710 over the dated community.

**5. Limit.** The outcome is tags on text. Monthly drift is descriptive. The head-specific interpretation awaits its own rotation band. TP136 applied the same history comparison to blogs.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP152-talk.json](../../../docs/exchange/r41/block-49/results/TP152-talk.json) · [w39_week41_public_histories.py](../../../scripts/w39_week41_public_histories.py) · [Report builder](../../../scripts/r48_reports.py)
