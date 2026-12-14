# R42-TP171-stories · Does using the second reader change the whole-text comparison?

**1. Question and prediction.** Does using the second reader change the whole-text comparison? Compare fixed forecasts with length and signed pleasantness from B alone or the paired mean of W and B. Use the source margins and the original length replay. Report 2,000 paired resamples and 200 shuffles.

**2. Source and size.** Class P. Hippocorpus V3, recalled stories only. No imagined story enters a fit. 2,779 texts. W scored 2,763 and B scored 2,763. The primary forecast uses 2,629 texts from 2,589 writers. Agreement on 2,763 paired texts was 0.96295. Across 2,647 means it was 0.96273.

**3. Registered quantities.**

| Reader | Outcome | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Corrected margin | Registered word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | Openness | 0.0437537 | -0.009929412 | 0.07978796 | 0.04369005 | -0.0102346 | 0.07978796 | 0.02811789 | -0.009749698 | 0.05559268 | 0.06561 | undecided |
| B | Stress from FEAR | -0.2424125 | -0.2784922 | -0.203011 | -0.2507235 | -0.2870966 | -0.2110209 | -0.0004567029 | -0.003529209 | 0.002410338 | 0.06561 | gone |
| B | Stress from worry | -0.2111551 | -0.2482839 | -0.1724975 | -0.2194661 | -0.2569028 | -0.1809564 | -0.001789863 | -0.008181616 | 0.004245964 | 0.06561 | gone |
| mean | Openness | 0.0408831 | -0.01370984 | 0.07847194 | 0.04082761 | -0.01382517 | 0.07847194 | 0.02610381 | -0.01061659 | 0.05435475 | 0.06561 | undecided |
| mean | Stress from FEAR | -0.2497008 | -0.2858165 | -0.2113143 | -0.2539483 | -0.2902244 | -0.2155108 | -6.591121e-05 | -0.002979063 | 0.002764116 | 0.06561 | gone |
| mean | Stress from worry | -0.2184434 | -0.2558443 | -0.1811086 | -0.2226909 | -0.2600997 | -0.1853403 | -0.002443681 | -0.008249311 | 0.003269128 | 0.06561 | gone |

**4. Verdict.** **second-reader check.** Primary corrected leads were B 0.04369 (95% interval -0.01023 to 0.07979) (undecided), mean 0.04083 (95% interval -0.01383 to 0.07847) (undecided). FEAR and worry both trailed the plain comparison for reported stress. The sentence-level test remains open.

**5. Limit.** Both readers can share errors. Paired means require both ratings on a text. Unobserved controls receive the training-fold mean. The original calibration and length comparisons stand. This check covers whole texts only. Dialogue roles may include returning participants. TP160-stories used W on the same primary forecast. TP163-TP104a supplied the stress comparison.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP171-stories.json](../../../docs/exchange/r42/block-39/results/TP171-stories.json) · [w39_week42_second.py](../../../scripts/w39_week42_second.py) · [R42-TP160-stories.md](../../../docs/exchange/r48/R42-TP160-stories.md) · [Report builder](../../../scripts/r48_reports.py)
