# R42-TP229-click · Do the frozen features improve prediction for unseen writers and tasks?

**1. Question and prediction.** Do the frozen features improve prediction for unseen writers and tasks? Look for .005 nats saved over ordinary two-part choice on both axes.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 7,334 decisions, 60 eligible writers, 20 tasks and all 25 intersections. Each fit excludes the target writers and tasks. Elapsed 22.286 seconds.

**3. Registered quantities.**

| model | all | gate | accepted | writer gain | lo | hi | task gain | lo | hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frequency | 1.767297 | 0.5365192 | 1.583879 | -0.01379717 | -0.02879517 | 0.0002191824 | -0.01369018 | -0.0211293 | -0.00678924 |
| ordinary | 1.751053 | 0.5308735 | 1.57024 | 0 | 0 | 0 | 0 | 0 | 0 |
| frozen .03 | 1.749944 | 0.530432 | 1.569381 | 0.003168343 | 0.001138268 | 0.005311988 | 0.001118181 | 0.0003379415 | 0.001916605 |
| hashed | 1.752946 | 0.5308735 | 1.572675 | 0.001601032 | -0.005651513 | 0.009361261 | -0.00179918 | -0.00477731 | 0.001204211 |

**4. Verdict.** **Description.** The .03 addition saved .003168 nats with equal writer weights and .001118 with equal task weights. Both missed .005.

**5. Limit.** Intervals use 2,000 resamples of each axis with forecasts fixed. Calibration and inputs were previously studied. The richer text score replaces the option model only. No personal or causal claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-click.json](../../../docs/exchange/r42/dec19c/block-170/results/TP229-click.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_choice.py](../../../scripts/w39_dec19c_choice.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-170/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
