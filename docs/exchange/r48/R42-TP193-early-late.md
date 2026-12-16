# R42-TP193-early-late · Do personal need weights predict channel readings as well across time as across alternating posts?

**1. Question and prediction.** Do personal need weights predict channel readings as well across time as across alternating posts? Reproduce all 40 alternating estimates, then change only the split. Use capped chronological order before filtering invalid readings, assigning an odd extra opening to the later half. Subtract alternating from dated own-minus-other skill. Resample whole writers jointly 2,000 times across the fixed predictions.

**2. Source and size.** Class P. Blog Authorship Corpus. Q45 supplied reader marks and Q57 supplied the saved scores. The signed and broader rosters overlap. 388 signed and 852 broader-roster writers. Relative posting dates joined both rosters. Day gaps compare the median dates of the two halves. The linked table gives all 40 estimates, paired intervals and usable writer counts.

**3. Registered quantities.**

| Roster | Fit | Writers | Odd | Even | Earlier | Later | Days Q1 | Median | Q3 | Lower / 10 | Interval below 0 | Above 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| signed | plain | 388 | 37159 | 37100 | 37100 | 37159 | 59.875 | 109 | 177 | 7 | 2 | 0 |
| signed | topics | 388 | 37159 | 37100 | 37100 | 37159 | 59.875 | 109 | 177 | 8 | 2 | 0 |
| valid | plain | 852 | 69547 | 69282 | 69281 | 69548 | 50.375 | 104.25 | 182.625 | 8 | 0 | 0 |
| valid | topics | 852 | 69547 | 69282 | 69281 | 69548 | 50.375 | 104.25 | 182.625 | 7 | 0 | 0 |

**4. Verdict.** **description.** On the signed roster, FEAR and SADNESS lost skill in both fits. Their topic-adjusted changes were −.002816 and −.002358. All twenty intervals on the broader roster included zero.

**5. Limit.** These are individual intervals across many comparisons with fitted forecasts held fixed. PRIDE is derived from nine scores and tags. Writing style can contribute to a relationship. The readings do not measure the writer’s own reported feelings. The earlier study split by turns. The time split checks transfer across a longer gap without replacing the original results.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP193-early-late.json](../../../docs/exchange/r42/block-96/results/TP193-early-late.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [w39_week42_r44_chronology.py](../../../scripts/w39_week42_r44_chronology.py) · [R40-TP120-first.md](../../../docs/exchange/r48/R40-TP120-first.md) · [TP193-early-late-paired.csv](../../../docs/exchange/r42/block-96/tables/TP193-early-late-paired.csv) · [Report builder](../../../scripts/r48_reports.py)
