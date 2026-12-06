# R41-TP136-needs-long · Does a blogger’s own need history predict later writing after removing the cap?

**1. Question and prediction.** Does a blogger’s own need history predict later writing after removing the cap? Compare ten-opening stretches with matched histories of other writers and the community active on the same dates.

**2. Source and size.** Class P. Open Blog Authorship Corpus, fixed reader B marks from Q45 and Q76. 420 writers with at least 150 usable openings. Forecasts used 128,833 openings. Monthly drift used 128,831.

**3. Registered quantities.**

| Comparison | Estimate | 95% lower | 95% upper | Margin | Shuffle passes | Shuffles | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own minus stranger | 0.809658 | 0.7888563 | 0.8286482 | 0.023 | 3 | 200 | met |
| Own minus dated community | 0.3748347 | 0.3352171 | 0.4151941 | 0.019 | 0 | 200 | met |
| Blend minus last stretch | 0.4485543 | 0.4191557 | 0.4782844 | unavailable | 0 | 200 | descriptive |
| blend | 0.3808415 | 0.3440357 | 0.4174765 | unavailable | unavailable | unavailable | reference |
| community | -0.01015864 | -0.023274 | 0.001494895 | unavailable | unavailable | unavailable | reference |
| last | -0.06771282 | -0.1327579 | -0.002919555 | unavailable | unavailable | unavailable | reference |
| own | 0.364721 | 0.3266288 | 0.4027401 | unavailable | unavailable | unavailable | reference |
| stranger | -0.444937 | -0.4688821 | -0.4210946 | unavailable | unavailable | unavailable | reference |
| drifts | 0.4769812 | 0.1543874 | 0.8756468 | unavailable | 0 | 200 | descriptive |
| returns_to_own | 0.4769812 | 0.1543874 | 0.8756468 | unavailable | 0 | 200 | descriptive |

**4. Verdict.** **both primary forecasts met.** Own history gained .8097 over another writer and .3748 over the dated community. Both gains cleared their margins.

**5. Limit.** Writer-resampled intervals. The outcome is a need assigned to text. Drift remains descriptive. The uncapped and capped cohorts differ in membership. The capped TP136 need study included 393 eligible writers.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP136-needs-long.json](../../../docs/exchange/r41/block-46/results/TP136-needs-long.json) · [w39_week41_setpoint.py](../../../scripts/w39_week41_setpoint.py) · [Report builder](../../../scripts/r48_reports.py)
