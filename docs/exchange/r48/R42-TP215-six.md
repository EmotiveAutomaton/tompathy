# R42-TP215-six · Can one earlier choice improve six-way prediction?

**1. Question and prediction.** Can one earlier choice improve six-way prediction? Improve over the calibration-selected nonpersonal rival by .005 nats per decision.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held native logs and TP19 ledger. Local research and aggregate reporting only. 1,628 decisions including 1,221 selections from 13 exposed evaluation writers. Elapsed 6.080 seconds.

**3. Registered quantities.**

| model | panel | menus | chosen | writer nats | gate nats | conditional nats | row accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| frequency | all | 1628 | 1221 | 1.736873 | 0.5394402 | 1.552333 | 0.25 |
| frequency | requested | 1618 | 1216 | 1.737533 | 0.5376438 | 1.552119 | 0.2484549 |
| frequency | prior | 1599 | 1197 | 1.786099 | 0.540793 | 1.603456 | 0.2514071 |
| flat | all | 1628 | 1221 | 1.736819 | 0.5323418 | 1.557031 | 0.2512285 |
| flat | requested | 1618 | 1216 | 1.73818 | 0.5309935 | 1.557222 | 0.249691 |
| flat | prior | 1599 | 1197 | 1.787665 | 0.5485734 | 1.593715 | 0.2514071 |
| twoPart | all | 1628 | 1221 | 1.722628 | 0.5299917 | 1.544183 | 0.245086 |
| twoPart | requested | 1618 | 1216 | 1.724408 | 0.5291986 | 1.544156 | 0.2435105 |
| twoPart | prior | 1599 | 1197 | 1.775963 | 0.5450749 | 1.58513 | 0.2451532 |
| hashed | all | 1628 | 1221 | 1.740486 | 0.5299917 | 1.557849 | 0.252457 |
| hashed | requested | 1618 | 1216 | 1.742234 | 0.5291986 | 1.557766 | 0.2509271 |
| hashed | prior | 1599 | 1197 | 1.78306 | 0.5450749 | 1.589371 | 0.2526579 |
| latest | all | 1628 | 1221 | 1.711784 | 0.5304483 | 1.530341 | 0.2487715 |
| latest | requested | 1618 | 1216 | 1.713489 | 0.5297648 | 1.530184 | 0.2472188 |
| latest | prior | 1599 | 1197 | 1.763314 | 0.5453374 | 1.567799 | 0.2489056 |
| earlier | all | 1628 | 1221 | 1.69385 | 0.5233609 | 1.514104 | 0.2856265 |
| earlier | requested | 1618 | 1216 | 1.696167 | 0.5231509 | 1.514188 | 0.2843016 |
| earlier | prior | 1599 | 1197 | 1.739134 | 0.5336575 | 1.546221 | 0.286429 |
| own | all | 1628 | 1221 | 1.722589 | 0.5265768 | 1.551065 | 0.2518428 |
| own | requested | 1618 | 1216 | 1.72511 | 0.5263647 | 1.551098 | 0.249691 |
| own | prior | 1599 | 1197 | 1.772781 | 0.540581 | 1.590819 | 0.2520325 |
| donor | all | 1628 | 1221 | 1.701855 | 0.5153247 | 1.539239 | 0.2585995 |
| donor | requested | 1618 | 1216 | 1.703685 | 0.5144554 | 1.539272 | 0.2564895 |
| donor | prior | 1599 | 1197 | 1.740319 | 0.524756 | 1.574107 | 0.2589118 |

**4. Verdict.** **Description.** The two-part model scored 1.722628 nats. One prior choice saved .000038 nats, 95% writer interval [−.033259, .023520]. Full earlier frequency scored 1.693850 as a secondary description.

**5. Limit.** The two-part gain over flat was .014191 [−.000599, .030417]. Personal halves +.00732 and −.00846 disagree. The one shared task holdout had 84 decisions from eight writers. Only 0–8 histories changed per shuffle. Ten of 200 cleared both conditions. No powered recovery gate. Frozen arms await G68. No ledger row. No change to any previously filed gate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP215-six.json](../../../docs/exchange/r42/dec18b/block-144/results/TP215-six.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_selector.py](../../../scripts/w39_dec18b_selector.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-144/workstation_cpu-plan.json) · [Report builder](../../../scripts/r48_reports.py)
