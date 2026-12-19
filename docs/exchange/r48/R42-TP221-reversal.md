# R42-TP221-reversal · What changes if the plan follows a revised goal?

**1. Question and prediction.** What changes if the plan follows a revised goal? Compare honouring the latest goal with retaining the first plan at matched case difficulty and attrition risk.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. Five plans on 33 development and 60 evaluation difficulty and fatigue cells. Three starting goals and three reversal rates. All assignment mass retained. Elapsed 0.005 seconds.

**3. Registered quantities.**

| initial goal | switch | policy | first plan | execution | transfer | transfer minus pre | target lower | missing | seconds | target upper | seconds per success |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delegate | 0 | initial | formula | 0.8082766 | 0.3790551 | -0.03584146 | 0.8082766 | 0.115 | 15 | 0.9232766 | 18.558 |
| delegate | 0 | current | formula | 0.8082766 | 0.3790551 | -0.03584146 | 0.8082766 | 0.115 | 15 | 0.9232766 | 18.558 |
| delegate | 0.12 | initial | formula | 0.7995148 | 0.3749463 | -0.03995019 | 0.7643746 | 0.1246 | 15 | 0.8889746 | 19.62389 |
| delegate | 0.12 | current | formula | 0.792702 | 0.3795515 | -0.035345 | 0.7689798 | 0.1246 | 17.1 | 0.8935798 | 22.23725 |
| delegate | 0.4 | initial | formula | 0.7790705 | 0.3653593 | -0.04953723 | 0.6619368 | 0.147 | 15 | 0.8089368 | 22.66077 |
| delegate | 0.4 | current | formula | 0.7563614 | 0.3807099 | -0.03418661 | 0.6772874 | 0.147 | 22 | 0.8242874 | 32.48252 |
| learn | 0 | initial | prefix | 0.6833925 | 0.4632374 | 0.04834087 | 0.4632374 | 0.115 | 50 | 0.5782374 | 107.936 |
| learn | 0 | current | prefix | 0.6833925 | 0.4632374 | 0.04834087 | 0.4632374 | 0.115 | 50 | 0.5782374 | 107.936 |
| learn | 0.12 | initial | prefix | 0.6759913 | 0.4582372 | 0.04334064 | 0.4762504 | 0.1246 | 50 | 0.6008504 | 104.9868 |
| learn | 0.12 | current | prefix | 0.6896168 | 0.4490268 | 0.03413026 | 0.4841669 | 0.1246 | 45.8 | 0.6087669 | 94.59548 |
| learn | 0.4 | initial | prefix | 0.6587217 | 0.4465699 | 0.03167342 | 0.506614 | 0.147 | 50 | 0.653614 | 98.69447 |
| learn | 0.4 | current | prefix | 0.7041401 | 0.4158687 | 0.000972168 | 0.5330024 | 0.147 | 36 | 0.6800024 | 67.5419 |
| mixed | 0 | initial | formula | 0.8082766 | 0.3790551 | -0.03584146 | 0.5936658 | 0.115 | 15 | 0.7086658 | 25.26674 |
| mixed | 0 | current | formula | 0.8082766 | 0.3790551 | -0.03584146 | 0.5936658 | 0.115 | 15 | 0.7086658 | 25.26674 |
| mixed | 0.12 | initial | formula | 0.7995148 | 0.3749463 | -0.03995019 | 0.5872305 | 0.1246 | 15 | 0.7118305 | 25.54363 |
| mixed | 0.12 | current | formula | 0.792702 | 0.3795515 | -0.035345 | 0.5918357 | 0.1246 | 17.1 | 0.7164357 | 28.89315 |
| mixed | 0.4 | initial | formula | 0.7790705 | 0.3653593 | -0.04953723 | 0.5722149 | 0.147 | 15 | 0.7192149 | 26.21393 |
| mixed | 0.4 | current | formula | 0.7563614 | 0.3807099 | -0.03418661 | 0.5875655 | 0.147 | 22 | 0.7345655 | 37.44263 |

**4. Verdict.** **Constructed check.** The development grid selected a full formula for delegation and mixed goals, and a worked prefix for learning. At .40 reversal the lower bound for initially learning rose from .50661 to .53300 under immediate adjustment. For delegation it rose from .66194 to .67729. Outcomes matched at zero reversal.

**5. Limit.** Lower assigns zero to missing outcomes and upper assigns one. Missing mass is .147 at .40 reversal. The bounds overlap. Seconds and performance are generated expectations, with no real delayed response or assent. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP221-reversal.json](../../../docs/exchange/r42/dec18b/block-165/results/TP221-reversal.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_stress.py](../../../scripts/w39_dec18b_stress.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-165/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [STRESS.md](../../../docs/exchange/r42/dec18b/STRESS.md) · [Report builder](../../../scripts/r48_reports.py)
