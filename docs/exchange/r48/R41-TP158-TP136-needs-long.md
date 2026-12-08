# R41-TP158-TP136-needs-long · Does the uncapped blog calibration detect a planted return to a set point?

**1. Question and prediction.** Does the uncapped blog calibration detect a planted return to a set point? Require at least eight of ten recoveries when a deviation retains half its size from one stretch to the next.

**2. Source and size.** Class P. Constructed histories shaped to the uncapped blog need panel of 420 writers and 128,833 openings. 420 simulated writers and 307 openings per writer. Three tables, 36 conditions, ten synthetic worlds per condition.

**3. Registered quantities.**

| Table | Stretch | World | Return rate or own share | Own over stranger pass fraction | Own over community pass fraction | Blend pass fraction | Return pass fraction | Drift pass fraction | Median growth or community gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| drift | 10 | SETPOINT | 0 | unavailable | unavailable | unavailable | 0.0000 | 0.0000 | -0.714591 |
| drift | 10 | SETPOINT | 0.5 | unavailable | unavailable | unavailable | 0.4000 | 0.0000 | -0.199790 |
| drift | 10 | SETPOINT | 0.8 | unavailable | unavailable | unavailable | 0.5000 | 0.0000 | -0.137461 |
| drift | 10 | SETPOINT | 0.9 | unavailable | unavailable | unavailable | 0.1000 | 0.0000 | 0.231271 |
| drift | 10 | SETPOINT | 0.95 | unavailable | unavailable | unavailable | 0.1000 | 0.0000 | 0.519853 |
| drift | 10 | WALK | 0 | unavailable | unavailable | unavailable | 0.0000 | 1.0000 | 0.975947 |
| drift | 10 | WALK_PLUS_RETURN | 0.8 | unavailable | unavailable | unavailable | 0.0000 | 0.4000 | 0.839193 |
| drift | 10 | NONE | 0 | unavailable | unavailable | unavailable | 0.0000 | 0.0000 | 4.322443 |
| drift | 10 | COMMUNITY | 0 | unavailable | unavailable | unavailable | 0.8000 | 0.0000 | -0.067559 |
| main | 10 | SETPOINT | 0.02 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.025489 |
| main | 10 | SETPOINT | 0.05 | 1.0000 | 0.2000 | 1.0000 | unavailable | unavailable | 0.001088 |
| main | 10 | SETPOINT | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.063614 |
| main | 10 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.218422 |
| main | 10 | WALK | 0 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.079172 |
| main | 10 | BOTH | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.148720 |
| main | 10 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.252433 |
| main | 10 | COMMUNITY | 0.05 | 1.0000 | 0.0000 | 0.6000 | unavailable | unavailable | -0.258790 |
| main | 10 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.032298 |
| main | 20 | SETPOINT | 0.02 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.052257 |
| main | 20 | SETPOINT | 0.05 | 1.0000 | 0.3000 | 1.0000 | unavailable | unavailable | 0.010286 |
| main | 20 | SETPOINT | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.102227 |
| main | 20 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.337689 |
| main | 20 | WALK | 0 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.129124 |
| main | 20 | BOTH | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.246130 |
| main | 20 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.528725 |
| main | 20 | COMMUNITY | 0.05 | 0.8000 | 0.0000 | 0.6000 | unavailable | unavailable | -0.378759 |
| main | 20 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.075592 |
| match | 10 | SETPOINT | 0.02 | 1.0000 | 0.0000 | 1.0000 | unavailable | unavailable | -0.025489 |
| match | 10 | SETPOINT | 0.05 | 1.0000 | 0.2000 | 1.0000 | unavailable | unavailable | 0.001088 |
| match | 10 | SETPOINT | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.063614 |
| match | 10 | SETPOINT | 0.25 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.218422 |
| match | 10 | WALK | 0 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.079172 |
| match | 10 | BOTH | 0.1 | 1.0000 | 1.0000 | 1.0000 | unavailable | unavailable | 0.148720 |
| match | 10 | COMMUNITY | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.252433 |
| match | 10 | COMMUNITY | 0.05 | 1.0000 | 0.0000 | 0.5000 | unavailable | unavailable | -0.258790 |
| match | 10 | NONE | 0 | 0.0000 | 0.0000 | 0.0000 | unavailable | unavailable | -0.032298 |

**4. Verdict.** **calibration missed.** The test detected the planted return in 4/10 worlds. Eight recoveries were required to interpret return to a set point in the blog panel.

**5. Limit.** Only the shape selectors in the three supplied tables changed. Each real table uses its eligible writers and rounded mean openings per writer. Main retains blocks 10 and 20, matched and drift retain block 10. The human-data history forecasts keep their own reported results. The capped TP136 calibration returned four of ten at the same planted rate for each of its two panel shapes.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP136-needs-long.json](../../../docs/exchange/r41/block-65/results/TP158-TP136-needs-long.json) · [w39_week41_setpoint_world.py](../../../scripts/w39_week41_setpoint_world.py) · [Report builder](../../../scripts/r48_reports.py)
