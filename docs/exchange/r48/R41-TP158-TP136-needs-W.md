# R41-TP158-TP136-needs-W · Does the drift test recover a planted set point at reader W’s panel size?

**1. Question and prediction.** Does the drift test recover a planted set point at reader W’s panel size? Require eight of ten recoveries when a deviation retains half its size across successive stretches.

**2. Source and size.** Class P. Synthetic histories shaped to reader W’s 81,306 eligible openings from 454 blog writers. 454 simulated writers with 179 openings each. Three tables of ten repetitions per condition, 360 synthetic worlds.

**3. Registered quantities.**

| Table | Stretch | World | Return rate or own share | Own over stranger pass fraction | Own over community pass fraction | Blend pass fraction | Return pass fraction | Drift pass fraction | Median growth or community gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| drift | 10 | SETPOINT | 0 | unavailable | unavailable | unavailable | 0.0000 | 0.0000 | -1.189233 |
| drift | 10 | SETPOINT | 0.5 | unavailable | unavailable | unavailable | 0.6000 | 0.0000 | -0.348843 |
| drift | 10 | SETPOINT | 0.8 | unavailable | unavailable | unavailable | 0.2000 | 0.0000 | 0.048361 |
| drift | 10 | SETPOINT | 0.9 | unavailable | unavailable | unavailable | 0.1000 | 0.0000 | 0.096141 |
| drift | 10 | SETPOINT | 0.95 | unavailable | unavailable | unavailable | 0.0000 | 0.0000 | 0.242029 |
| drift | 10 | WALK | 0 | unavailable | unavailable | unavailable | 0.0000 | 0.5000 | 0.851539 |
| drift | 10 | WALK_PLUS_RETURN | 0.8 | unavailable | unavailable | unavailable | 0.0000 | 0.1000 | 0.584781 |
| drift | 10 | NONE | 0 | unavailable | unavailable | unavailable | 0.0000 | 0.0000 | 1.440776 |
| drift | 10 | COMMUNITY | 0 | unavailable | unavailable | unavailable | 1.0000 | 0.0000 | -0.821705 |
| main | 10 | SETPOINT | 0.02 | 1.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.057763 |
| main | 10 | SETPOINT | 0.05 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.030922 |
| main | 10 | SETPOINT | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.034478 |
| main | 10 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.189852 |
| main | 10 | WALK | 0 | 1.0000 | 0.2000 | 1.0000 | unavailable | unavailable | 0.002286 |
| main | 10 | BOTH | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.096494 |
| main | 10 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.314656 |
| main | 10 | COMMUNITY | 0.05 | 0.2000 | 0.0000 | 0.1000 | unavailable | unavailable | -0.319346 |
| main | 10 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.064057 |
| main | 20 | SETPOINT | 0.02 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.164311 |
| main | 20 | SETPOINT | 0.05 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.088127 |
| main | 20 | SETPOINT | 0.1 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | 0.002314 |
| main | 20 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.277485 |
| main | 20 | WALK | 0 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.041484 |
| main | 20 | BOTH | 0.1 | 1.0000 | 0.9000 | 1.0000 | unavailable | unavailable | 0.106460 |
| main | 20 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.745643 |
| main | 20 | COMMUNITY | 0.05 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.553327 |
| main | 20 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.193551 |
| match | 10 | SETPOINT | 0.02 | 1.0000 | 0.0000 | 0.1000 | unavailable | unavailable | -0.057763 |
| match | 10 | SETPOINT | 0.05 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.030922 |
| match | 10 | SETPOINT | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.034478 |
| match | 10 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.189852 |
| match | 10 | WALK | 0 | 1.0000 | 0.2000 | 1.0000 | unavailable | unavailable | 0.002286 |
| match | 10 | BOTH | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.096494 |
| match | 10 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.314656 |
| match | 10 | COMMUNITY | 0.05 | 0.3000 | 0.0000 | 0.1000 | unavailable | unavailable | -0.319346 |
| match | 10 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.064057 |

**4. Verdict.** **calibration missed.** The return test passed in 6/10 worlds at the registered half-deviation setting. The threshold was 8/10.

**5. Limit.** Only the shape selectors in the three supplied tables changed. Each real table uses its eligible writers and rounded mean openings per writer. Main retains blocks 10 and 20, matched and drift retain block 10. These are synthetic recoveries. The separate real-data forecasts retain their recorded results. TP154 supplied reader W’s roster size. The adjacent B calibration reported four recoveries in ten at the uncapped B shape.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP136-needs-W.json](../../../docs/exchange/r41/block-67/results/TP158-TP136-needs-W.json) · [w39_week41_setpoint_world.py](../../../scripts/w39_week41_setpoint_world.py) · [Report builder](../../../scripts/r48_reports.py)
