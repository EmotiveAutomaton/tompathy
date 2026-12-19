# R42-TP219-portability · How fragile is a correction forecast when purpose changes?

**1. Question and prediction.** How fragile is a correction forecast when purpose changes? Enumerate indistinguishable histories. At a half chance of reversal, knowing the rate should match a history-blind forecast.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. 24 cells from four historical reliabilities and six reversal probabilities. Two equiprobable purposes and correction probabilities .70 or .30. Elapsed 0.002 seconds.

**3. Registered quantities.**

| reliability | flip | blind | frozen | known rate | explicit | frozen gain | blind crossing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.5 | 0 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.5 | 0.1 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.5 | 0.25 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.5 | 0.5 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.5 | 0.75 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.5 | 1 | 0.6931472 | 0.6931472 | 0.6931472 | 0.6108643 | 0 | 0 |
| 0.6 | 0 | 0.6931472 | 0.6899438 | 0.6899438 | 0.6108643 | 0.003203422 | 0.2497325 |
| 0.6 | 0.1 | 0.6931472 | 0.6912265 | 0.6910978 | 0.6108643 | 0.001920681 | 0.2497325 |
| 0.6 | 0.25 | 0.6931472 | 0.6931506 | 0.692347 | 0.6108643 | -3.4309e-06 | 0.2497325 |
| 0.6 | 0.5 | 0.6931472 | 0.6963575 | 0.6931472 | 0.6108643 | -0.003210284 | 0.2497325 |
| 0.6 | 0.75 | 0.6931472 | 0.6995643 | 0.692347 | 0.6108643 | -0.006417137 | 0.2497325 |
| 0.6 | 1 | 0.6931472 | 0.7027712 | 0.6899438 | 0.6108643 | -0.00962399 | 0.2497325 |
| 0.75 | 0 | 0.6931472 | 0.6730117 | 0.6730117 | 0.6108643 | 0.02013551 | 0.2483014 |
| 0.75 | 0.1 | 0.6931472 | 0.681121 | 0.680292 | 0.6108643 | 0.01202621 | 0.2483014 |
| 0.75 | 0.25 | 0.6931472 | 0.6932849 | 0.6881388 | 0.6108643 | -0.0001377419 | 0.2483014 |
| 0.75 | 0.5 | 0.6931472 | 0.7135582 | 0.6931472 | 0.6108643 | -0.020411 | 0.2483014 |
| 0.75 | 0.75 | 0.6931472 | 0.7338314 | 0.6881388 | 0.6108643 | -0.04068425 | 0.2483014 |
| 0.75 | 1 | 0.6931472 | 0.7541047 | 0.6730117 | 0.6108643 | -0.06095751 | 0.2483014 |
| 0.9 | 0 | 0.6931472 | 0.6410355 | 0.6410355 | 0.6108643 | 0.0521117 | 0.2455156 |
| 0.9 | 0.1 | 0.6931472 | 0.6622609 | 0.6600115 | 0.6108643 | 0.03088629 | 0.2455156 |
| 0.9 | 0.25 | 0.6931472 | 0.694099 | 0.680292 | 0.6108643 | -0.0009518347 | 0.2455156 |
| 0.9 | 0.5 | 0.6931472 | 0.7471626 | 0.6931472 | 0.6108643 | -0.05401537 | 0.2455156 |
| 0.9 | 0.75 | 0.6931472 | 0.8002261 | 0.680292 | 0.6108643 | -0.1070789 | 0.2455156 |
| 0.9 | 1 | 0.6931472 | 0.8532896 | 0.6410355 | 0.6108643 | -0.1601424 | 0.2455156 |

**4. Verdict.** **Constructed check.** At .75 reliability, fixed history saved .02014 nats when purpose held. The saving vanished at .24830 reversal probability and became a loss of .02041 at .5. The three informative histories crossed between .24552 and .24973. Explicit current purpose had .61086 expected loss.

**5. Limit.** Exploratory bound prompted by TP219-correction. At .5 reliability history never helps. This idealized two-purpose law cannot estimate reversal rates or attribute the earlier simulated gain to a human motive. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP219-portability.json](../../../docs/exchange/r42/dec18b/block-167/results/TP219-portability.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_reversals.py](../../../scripts/w39_dec18b_reversals.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-167/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [REVERSALS.md](../../../docs/exchange/r42/dec18b/REVERSALS.md) · [Report builder](../../../scripts/r48_reports.py)
