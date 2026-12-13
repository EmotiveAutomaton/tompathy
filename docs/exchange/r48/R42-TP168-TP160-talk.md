# R42-TP168-TP160-talk · Does the full talk-page lead hold in both prespecified halves of the speakers?

**1. Question and prediction.** Does the full talk-page lead hold in both prespecified halves of the speakers? Hash each speaker’s key with the R42 half prefix. In each half, retain the original five forecast folds and refit the length and pleasantness controls. Use the parent margins .028370 and .059904, 2,000 fixed-forecast speaker draws and 200 shuffles.

**2. Source and size.** Class P. ConvoKit Wiki corpus, CC BY-SA 4.0. Q80 and Q81 cover the registered messages and the outcome is the administrator flag. 2,948 speakers and 190,368 messages in two disjoint speaker groups.

**3. Registered quantities.**

| Half | Word | Speakers | Messages | Controls | Quantity | Estimate | Lower 95% | Upper 95% | Shuffle passes / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | kept | 1474 | 99606 | length | lead | 0.1676067 | 0.1058263 | 0.2155617 | 1 |
| 0 | kept | 1474 | 99606 | length | lead_corrected | 0.1676067 | 0.1058263 | 0.2155617 | 1 |
| 0 | kept | 1474 | 99606 | length | adds | 0.1613308 | 0.1013973 | 0.2086682 | 3 |
| 0 | kept | 1474 | 99606 | registered | lead | 0.1676067 | 0.1017108 | 0.2110491 | 0 |
| 0 | kept | 1474 | 99606 | registered | lead_corrected | 0.1676067 | 0.1012467 | 0.2110491 | 0 |
| 0 | kept | 1474 | 99606 | registered | adds | 0.1596684 | 0.09650654 | 0.2032747 | 2 |
| 1 | kept | 1474 | 90762 | length | lead | 0.1719012 | 0.0971024 | 0.2383421 | 0 |
| 1 | kept | 1474 | 90762 | length | lead_corrected | 0.1719012 | 0.0971024 | 0.2383421 | 0 |
| 1 | kept | 1474 | 90762 | length | adds | 0.1690412 | 0.0960503 | 0.2332779 | 0 |
| 1 | kept | 1474 | 90762 | registered | lead | 0.1825005 | 0.1065201 | 0.2429879 | 1 |
| 1 | kept | 1474 | 90762 | registered | lead_corrected | 0.1822826 | 0.1063032 | 0.2429185 | 1 |
| 1 | kept | 1474 | 90762 | registered | adds | 0.1783028 | 0.1054798 | 0.2349162 | 1 |

**4. Verdict.** **kept / kept.** The corrected lead was 0.16761 (95% interval 0.10125 to 0.21105) in half 0 and 0.18228 (95% interval 0.10630 to 0.24292) in half 1. The two estimates have the same sign.

**5. Limit.** The halves share the full-source calibration and the original fitted topic and need forecasts. The comparison concerns recorded roles. The separate TP173 margin for added skill is unavailable. TP160-talk replaces the provisional 20-message estimate. Both earlier speaker halves had kept that lead.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-TP160-talk.json](../../../docs/exchange/r42/block-39/results/TP168-TP160-talk.json) · [w39_week42_event_forecast_halves.py](../../../scripts/w39_week42_event_forecast_halves.py) · [R42-TP160-talk.md](../../../docs/exchange/r48/R42-TP160-talk.md) · [R42-TP168-TP160-talk-early.md](../../../docs/exchange/r48/R42-TP168-TP160-talk-early.md) · [Report builder](../../../scripts/r48_reports.py)
