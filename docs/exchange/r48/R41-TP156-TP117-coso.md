# R41-TP156-TP117-coso · Do the saved topic forecasts predict held-out ratings better than simple text features?

**1. Question and prediction.** Do the saved topic forecasts predict held-out ratings better than simple text features? Compare each fixed TP117 forecast with simple features on the same writers and folds.

**2. Source and size.** Class P. CoSoWELL Release 2. Original TP117 forecasts and held-out outcomes. 1,506 writers and 8,832 texts. Each row gives the number with the target rating. Reader B valence was available on 0 texts.

**3. Registered quantities.**

| Original fit | Outcome | Writers | Topic Spearman correlation | Plain-feature correlation | Difference | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| both-k16-adjusted | contact | 1261 | 0.1018068 | -0.04772515 | 0.149532 | 0.07309671 | 0.2232916 |
| both-k16-adjusted | network | 1259 | 0.1564638 | -0.06360674 | 0.2200705 | 0.1465958 | 0.2918514 |
| both-k16-adjusted | loneliness | 1260 | 0.01913448 | -0.04883257 | 0.06796704 | -0.007046151 | 0.1376395 |
| both-k32-adjusted | contact | 1261 | 0.04206613 | -0.04772515 | 0.08979128 | 0.0124618 | 0.1655633 |
| both-k32-adjusted | network | 1259 | 0.1649259 | -0.06360674 | 0.2285326 | 0.1546334 | 0.3041682 |
| both-k32-adjusted | loneliness | 1260 | 0.04718315 | -0.04883257 | 0.09601572 | 0.02070889 | 0.1720731 |
| both-k8-adjusted | contact | 1261 | 0.09124683 | -0.04772515 | 0.138972 | 0.06098095 | 0.2093757 |
| both-k8-adjusted | network | 1259 | 0.1473128 | -0.06360674 | 0.2109195 | 0.1361195 | 0.2818972 |
| both-k8-adjusted | loneliness | 1260 | 0.08774193 | -0.04883257 | 0.1365745 | 0.05973238 | 0.2099464 |

**4. Verdict.** **paired baseline comparison.** 8 of 9 intervals favoured topics, 0 favoured the simple baseline and 1 included zero.

**5. Limit.** Mean log words per text. Worry Waves additionally uses available reader B event valence with training-fold mean imputation. Paired intervals resample writers with their forecasts fixed. Topic counts and text-type adjustments share the same people and folds. The 2,000 writer resamples give pointwise intervals across overlapping conditions. TP117 supplies the original writer-held-out predictions and source-specific outcomes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP117-coso.json](../../../docs/exchange/r41/block-64/results/TP156-TP117-coso.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
