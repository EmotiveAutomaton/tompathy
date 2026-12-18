# R42-TP205-cal · Can a corner head recover increasing links to a hidden direction?

**1. Question and prediction.** Can a corner head recover increasing links to a hidden direction? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT, 6,600 events from 2,379 writers. TP205-build. Five writer folds. 486.999 seconds.

**3. Registered quantities.**

| Kind | Trials per link | .10 | .20 | .30 |
| --- | --- | --- | --- | --- |
| anger | 20 | 8 | 15 | 15 |
| fear | 20 | 10 | 14 | 15 |
| sadness | 20 | 6 | 11 | 16 |
| disgust | 20 | 10 | 14 | 16 |
| shame | 20 | 5 | 9 | 14 |
| pooled | 100 | 39 | 63 | 76 |

**4. Verdict.** **calibration.** Recovery rose from 39 to 63 to 76 per 100 pooled trials. Each feeling had nondecreasing recovery. This tests condition 1 alone.

**5. Limit.** A first-panel comparison alone cannot decide the two-source claim. Corner selection and high intensity can overlap. Per kind, train on the upper third along each of 20 seeded unit directions. Generate standardised targets correlated .10, .20 and .30 with the projection using matched orthogonal noise. Require point gain above the 95th percentile of 100 fixed random thirds at each link. Use op_blocks point gains without interval decisions.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP205-cal.json](../../../docs/exchange/r42/block-123/results/TP205-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [trials45B-plan.json](../../../docs/exchange/r42/block-123/trials45B-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [w39_week42_r45_trials.py](../../../scripts/w39_week42_r45_trials.py) · [Report builder](../../../scripts/r48_reports.py)
