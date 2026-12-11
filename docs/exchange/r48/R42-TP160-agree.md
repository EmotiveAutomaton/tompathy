# R42-TP160-agree · How closely do B and W agree on signed pleasantness within each source?

**1. Question and prediction.** How closely do B and W agree on signed pleasantness within each source? Subtract unpleasantness from pleasantness, pair the same texts and weight each writer equally in the writer correlation. Keep the text correlation and both readers’ distributions.

**2. Source and size.** Class P. Five current agreement samples plus the three historical appraisal panels. Eight separate source rows; no pooling. See the paired counts for each row.

**3. Registered quantities.**

| Source | Sample writers | Paired writers | Sample texts | Paired texts | Writer r | Text r | B writer mean | B writer SD | W writer mean | W writer SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories | 300 | 300 | 312 | 312 | 0.9728915 | 0.9721176 | 0.9616667 | 3.357484 | 0.9294444 | 3.304476 |
| coso | 300 | 300 | 1754 | 1745 | 0.9643961 | 0.9442266 | 0.9885926 | 1.790067 | 1.099375 | 1.691909 |
| negotiation | 300 | 300 | 1673 | 1673 | 0.7888914 | 0.7148944 | 1.621301 | 1.311119 | 1.968657 | 1.330706 |
| forum | 300 | 300 | 3041 | 2953 | 0.7313394 | 0.7049304 | -0.8796071 | 1.054085 | -0.03073928 | 1.09333 |
| talk | 300 | 299 | 6000 | 5897 | 0.9142452 | 0.7719687 | 0.5605362 | 1.24194 | 0.7596504 | 1.251634 |
| events | 2379 | 2379 | 6600 | 6600 | 0.9332842 | 0.9302262 | -0.1914408 | 2.891969 | -0.1466092 | 2.938727 |
| waves-events | 511 | 511 | 606 | 606 | 0.9584241 | 0.9641897 | -0.2964775 | 3.464055 | -0.1956947 | 3.511772 |
| support | 1104 | 1104 | 1104 | 1104 | 0.9515418 | 0.9515418 | 1.13587 | 3.244228 | 1.281703 | 3.164767 |

**4. Verdict.** **descriptive.** All eight writer correlations are positive. On the talk sample, 299 of 300 speakers supplied paired readings on 5,897 of 6,000 messages: writer r=.9142, text r=.7720.

**5. Limit.** Agreement is not accuracy. Both readers can share an error; averaging over the writer’s texts can raise agreement relative to the text-level correlation. Seven source agreements reproduce earlier calibration inputs; the talk sample supplies the new agreement.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-agree.json](../../../docs/exchange/r42/block-16/results/TP160-agree.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [TP160-agree-agreement.csv](../../../docs/exchange/r42/block-16/tables/TP160-agree-agreement.csv) · [Report builder](../../../scripts/r48_reports.py)
