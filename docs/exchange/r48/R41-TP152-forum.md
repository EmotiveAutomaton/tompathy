# R41-TP152-forum · Does a speaker’s own tag history predict later messages across dates?

**1. Question and prediction.** Does a speaker’s own tag history predict later messages across dates? Compare ten-message stretches with another speaker and with the community writing on the same dates.

**2. Source and size.** Class P. Change My View winning arguments, ConvoKit. 141 eligible speakers, 40,922 dated messages; 34,907 speakers in the dated source.

**3. Registered quantities.**

| Comparison | Gain | Writer 95% lower | Writer 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| own_minus_stranger | 0.2909131 | 0.2356849 | 0.3566223 | 0.023 | 4 | 200 | descriptive |
| own_minus_community | 0.08737801 | 0.01740978 | 0.1698943 | 0.019 | 0 | 200 | descriptive |
| adds_to_last | 0.5157461 | 0.4575894 | 0.5820841 | unavailable | 0 | 200 | descriptive |
| returns_to_own growth | 0.4715815 | 0.1547107 | 0.8529114 | unavailable | 0 | 200 | descriptive |
| returns_to_own first_step | 0.04677267 | 0.04052527 | 0.05312081 | unavailable | 0 | 200 | descriptive |
| drifts growth | 0.4715815 | 0.1547107 | 0.8529114 | unavailable | 0 | 200 | descriptive |
| drifts first_step | 0.04677267 | 0.04052527 | 0.05312081 | unavailable | 0 | 200 | descriptive |

**4. Verdict.** **descriptive, under 300 speakers.** Own history gained 0.2909 over another speaker and 0.0874 over the dated community.

**5. Limit.** The outcome is tags on text. Monthly drift is descriptive. The head-specific interpretation awaits its own rotation band. The 141-person sample falls below the 300-person rule. TP136 applied the same history comparison to blogs.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP152-forum.json](../../../docs/exchange/r41/block-49/results/TP152-forum.json) · [w39_week41_public_histories.py](../../../scripts/w39_week41_public_histories.py) · [Report builder](../../../scripts/r48_reports.py)
