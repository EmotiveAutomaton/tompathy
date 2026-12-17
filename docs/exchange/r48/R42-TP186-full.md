# R42-TP186-full · Did need tags improve prediction of the feeling after the recorded ratings?

**1. Question and prediction.** Did need tags improve prediction of the feeling after the recorded ratings? Hold the writer’s ratings, log word count and reader B pleasantness. The stricter step also holds all ten channel scores. Only the matched panel includes the five onlookers’ means.

**2. Source and size.** Class P. Recalled events with verified writer groups and held readings. 6,600 events from 2,379 writers. 0.903122 minutes. Five grouped folds, 2,000 resamples, 200 shuffles, seed zero.

**3. Registered quantities.**

| Feeling | Half | Events | Step | Gain | Lower | Upper | Band low | Band high | Margin | Shuffles | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | All | 6600 | need_after_all | 0.0132827 | 0.01133272 | 0.01523128 | 0.004057884 | 0.008087189 | 0.018916 | 0/200 |  |
| All | All | 6600 | need_after_plain | 0.02333999 | 0.02079432 | 0.02579437 | 0.008658016 | 0.01519954 | 0.027716 | 0/200 |  |

**4. Verdict.** **description.** Both gains exceeded the rotation bands and fell below their calibrated margins. Neither shows an improvement beyond cleaner measurement of the writer’s ratings.

**5. Limit.** The onlooker comparison has limited sensitivity to weaker effects. The descriptive designs cannot establish that needs select a feeling. Retain the original calibration and source restrictions.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP186-full.json](../../../docs/exchange/r42/block-120/results/TP186-full.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_panels.py](../../../scripts/w39_week42_r44_panels.py) · [Report builder](../../../scripts/r48_reports.py)
