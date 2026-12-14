# R42-TP175-three-ratings · Does the ISEAR event-level advantage persist without the two responsibility indicators?

**1. Question and prediction.** Does the ISEAR event-level advantage persist without the two responsibility indicators? Exploratory. Estimate the joint mean for just these three ratings in the full sample and both halves. Use the original blocks, five person-disjoint folds, 200 rotated need heads, 2,000 whole-person draws, 200 shuffles and seed zero. Verify each rating against its saved parent.

**2. Source and size.** Class P. ISEAR. The ratings are the source variables PLEA, EXPC, INTS and, for the five-score analysis, two CAUS indicators. 7,666 events and 1,096 people. Five have incomplete feeling sets. Counts for each outcome are in the linked table.

**3. Registered quantities.**

| Panel | Step | People | Rows | Mean gain | Lower 95% | Upper 95% | Band low | Band high | Above band | Shuffle passes / 200 | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | need_after_all | 548 | 3833 | 0.0258857 | 0.01581046 | 0.03640225 | 0.002703772 | 0.02585462 | True | 0 | exploratory |
| 1 | need_after_all | 548 | 3833 | 0.01318189 | 0.004409784 | 0.02118625 | -0.002318652 | 0.01786883 | False | 0 | exploratory |
| all | need_after_all | 1096 | 7666 | 0.01980477 | 0.01334227 | 0.02622659 | 0.003497187 | 0.02006181 | False | 0 | exploratory |

**4. Verdict.** **exploratory.** Half 0 mean gain 0.02589 (95% interval 0.01581 to 0.03640), above the rotation band [0.00270, 0.02585]. Half 1 mean gain 0.01318 (95% interval 0.00441 to 0.02119), within or below the rotation band [-0.00232, 0.01787]. Whole sample mean gain 0.01980 (95% interval 0.01334 to 0.02623), within or below the rotation band [0.00350, 0.02006].

**5. Limit.** A positive interval and a mean above the rotated band in all three panels would support a broader reading. Otherwise qualify the scope of the five-score result. No threshold calibrated for three ratings. No new claim or change to the original five-score result. The full five-score mean and both halves cleared their bands. Only the two indicators derived from the cause question cleared individual bands in the full sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP175-three-ratings.json](../../../docs/exchange/r42/block-42/results/TP175-three-ratings.json) · [w39_week42_topup_isear.py](../../../scripts/w39_week42_topup_isear.py) · [R42-TP175-cal.md](../../../docs/exchange/r48/R42-TP175-cal.md) · [w39_week42_isear_sensitivity_registration.json](../../../scripts/w39_week42_isear_sensitivity_registration.json) · [TP175-three-ratings-scores.csv](../../../docs/exchange/r42/block-42/tables/TP175-three-ratings-scores.csv) · [Report builder](../../../scripts/r48_reports.py)
