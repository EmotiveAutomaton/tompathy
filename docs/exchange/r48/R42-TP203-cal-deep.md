# R42-TP203-cal-deep · Can the partial rank link recover planted distance effects?

**1. Question and prediction.** Can the partial rank link recover planted distance effects? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Simulations matching the seven ISEAR feeling counts and missing intensity pattern. 7 cells of 100 trials. 560 additional trials in 12.654 seconds.

**3. Registered quantities.**

| Form | Cell | Trials | 2.5% | Median | 95% | 97.5% | Margin | Above margin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | independent | 100 | -0.03009482 | -0.001382948 | 0.01778456 | 0.02263979 | 0.1370955 | 0 |
| plain | near | 100 | -0.04079133 | -0.01345072 | 0.0002139834 | 0.00868959 | 0.1370955 | 0 |
| plain | radial | 100 | 0.09367845 | 0.1198786 | 0.1370955 | 0.1466126 | 0.1370955 | 5 |
| plain | 0.05 | 100 | 0.02526394 | 0.04038189 | 0.05211606 | 0.0534083 | 0.1370955 | 0 |
| plain | 0.1 | 100 | 0.06829267 | 0.08269912 | 0.09448756 | 0.09571896 | 0.1370955 | 0 |
| plain | 0.2 | 100 | 0.1531964 | 0.1663806 | 0.1764183 | 0.1787603 | 0.1370955 | 100 |
| plain | 0.3 | 100 | 0.237959 | 0.2499249 | 0.2597371 | 0.261498 | 0.1370955 | 100 |

**4. Verdict.** **calibration.** Recovery rose from zero of 100 at .05 and .10 to 100 of 100 at .20 and .30. The radial control set the margin at .137095, up from .127514. The observed link of .09246 remains below it.

**5. Limit.** ISEAR has no clear measure of how much the event mattered. The line remains open. Retrospective reports cannot establish what caused the feeling. IW retains all 20 saved trials per cell and adds 80. Use the larger of the original and enlarged control margins. The recovery criterion scales from 16 of 20 to 80 of 100. Sample answers independently within feeling at observed frequencies. Reuse each design across conditions. Order observed intensity levels by noise, noise plus half the standardised own or radial score, or the indicated mixture of residual distance and orthogonal noise. Compare point links to the largest control 95th percentile. Planted sizes refer to the continuous signal before discretisation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP203-cal-deep.json](../../../docs/exchange/r42/block-131/results/TP203-cal-deep.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_corner.py](../../../scripts/w39_week42_r45_corner.py) · [R42-TP203-cal.md](../../../docs/exchange/r48/R42-TP203-cal.md) · [DEEP.md](../../../docs/exchange/r42/block-131/DEEP.md) · [Report builder](../../../scripts/r48_reports.py)
