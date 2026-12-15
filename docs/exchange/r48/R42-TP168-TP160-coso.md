# R42-TP168-TP160-coso · Does the original result hold in both writer halves?

**1. Question and prediction.** Does the original result hold in both writer halves? Split all original writers by the registered hash, preserving their full text histories and original forecast folds. Each half keeps the original fold assignments and refits the plain comparison using its training writers. Both halves use the parent's calibration.

**2. Source and size.** Class P. CoSoWELL narratives 1506 writers

**3. Registered quantities.**

| Half | Writers | Texts | adds | Lower 95% | Upper 95% | Shuffle passes of 200 | Parent verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 753 | 4323 | 0.0374402 | 0.008007793 | 0.05837767 | 3 | met |
| 1 | 753 | 4509 | 0.04267791 | 0.01143382 | 0.06767397 | 1 | met |

**4. Verdict.** **both halves met.** Adding the readings improved prediction in both halves.

**5. Limit.** Half-sample results concern the original held-out forecast and source. The original calibrated comparison and the two length replays remain in the linked receipt.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP168-TP160-coso.json](../../../docs/exchange/r42/block-59/results/TP168-TP160-coso.json) · [w39_week42_event_forecast_halves.py](../../../scripts/w39_week42_event_forecast_halves.py) · [Report builder](../../../scripts/r48_reports.py)
