# R41-TP156-TP141-support · Do the original topic and tag forecasts outperform plain text features?

**1. Question and prediction.** Do the original topic and tag forecasts outperform plain text features? Mean log words per text and mean available reader B pleasantness minus unpleasantness. Missing writer valence receives the scored training fold mean.

**2. Source and size.** Class P. Foundational Tests of the Need-Support Model (CC0). 1,104 writers and 1,104 texts. Reader B supplied valence for 1,104 texts from 1,104 writers.

**3. Registered quantities.**

| Topics | Rating | Forecast | Original skill | Plain skill | Difference | Paired 95% lower | Paired 95% upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | competence | topics | 0.2642498 | 0.4883248 | -0.224075 | -0.2860412 | -0.1649626 |
| 16 | competence | extra | 0.2449715 | 0.4883248 | -0.2433533 | -0.3018544 | -0.1813754 |
| 16 | competence | both | 0.2990531 | 0.4883248 | -0.1892717 | -0.2492726 | -0.1296812 |
| 16 | relatedness | topics | 0.2920443 | 0.5981611 | -0.3061168 | -0.3685775 | -0.2439894 |
| 16 | relatedness | extra | 0.3562098 | 0.5981611 | -0.2419513 | -0.304351 | -0.1855938 |
| 16 | relatedness | both | 0.369133 | 0.5981611 | -0.229028 | -0.2884672 | -0.1741735 |
| 8 | competence | topics | 0.186521 | 0.4883248 | -0.3018038 | -0.368612 | -0.2363266 |
| 8 | competence | extra | 0.2449715 | 0.4883248 | -0.2433533 | -0.3018544 | -0.1813754 |
| 8 | competence | both | 0.2599919 | 0.4883248 | -0.2283329 | -0.2886152 | -0.1680981 |
| 8 | relatedness | topics | 0.2612786 | 0.5981611 | -0.3368825 | -0.3997441 | -0.2728789 |
| 8 | relatedness | extra | 0.3562098 | 0.5981611 | -0.2419513 | -0.304351 | -0.1855938 |
| 8 | relatedness | both | 0.3650339 | 0.5981611 | -0.2331272 | -0.2931707 | -0.1760683 |

**4. Verdict.** **descriptive paired baseline.** Of 12 paired intervals, 0 favoured the original forecast, 12 favoured plain features and 0 included zero.

**5. Limit.** A single recalled episode supplies a coarse topic representation of its writer. The source-specific TP141 comparison supplied the original held-out results.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP156-TP141-support.json](../../../docs/exchange/r41/block-56/results/TP156-TP141-support.json) · [w39_week41_plain.py](../../../scripts/w39_week41_plain.py) · [Report builder](../../../scripts/r48_reports.py)
