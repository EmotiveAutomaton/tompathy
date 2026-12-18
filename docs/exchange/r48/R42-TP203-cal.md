# R42-TP203-cal · Can the partial rank link recover planted distance effects?

**1. Question and prediction.** Can the partial rank link recover planted distance effects? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Simulations matching the seven ISEAR feeling counts and missing intensity pattern. Run time 3.928 seconds.

**3. Registered quantities.**

| Form | Cell | Trials | 2.5% | Median | 95% | 97.5% | Margin | Above margin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | independent | 20 | -0.01717804 | -0.003735534 | 0.01137082 | 0.01144906 | 0.1275144 | 0 |
| plain | near | 20 | -0.03246338 | -0.01452289 | -0.002243165 | -0.0009454265 | 0.1275144 | 0 |
| plain | radial | 20 | 0.1023329 | 0.115388 | 0.1275144 | 0.1292148 | 0.1275144 | 1 |
| plain | 0.05 | 20 | 0.03437005 | 0.03924685 | 0.05071635 | 0.05129848 | 0.1275144 | 0 |
| plain | 0.1 | 20 | 0.0753401 | 0.08323608 | 0.09383084 | 0.09415201 | 0.1275144 | 0 |
| plain | 0.2 | 20 | 0.1561055 | 0.1686218 | 0.1729396 | 0.1740875 | 0.1275144 | 20 |
| plain | 0.3 | 20 | 0.240454 | 0.2511914 | 0.2552051 | 0.2552097 | 0.1275144 | 20 |

**4. Verdict.** **calibration.** Recovery rose from zero at .05 and .10 to 20 of 20 at .20 and .30. The largest control margin was .12751. No fallback was used.

**5. Limit.** ISEAR has no clear measure of how much the event mattered. The line remains open. Retrospective reports cannot establish what caused the feeling. 20 panels per condition. Sample answers independently within feeling at observed frequencies. Reuse each design across conditions. Order observed intensity levels by noise, noise plus half the standardised own or radial score, or the indicated mixture of residual distance and orthogonal noise. Compare point links to the largest control 95th percentile. Planted sizes refer to the continuous signal before discretisation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP203-cal.json](../../../docs/exchange/r42/block-128/results/TP203-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_corner.py](../../../scripts/w39_week42_r45_corner.py) · [R42-TP212-fields.md](../../../docs/exchange/r48/R42-TP212-fields.md) · [Report builder](../../../scripts/r48_reports.py)
