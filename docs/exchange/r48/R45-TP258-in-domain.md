# R45-TP258-in-domain · Do reader scores predict an award better than reply length, order and courtesy?

**1. Question and registration.** Do reader scores predict an award better than reply length, order and courtesy? The hybrid should improve held log likelihood over the full embedding.

**2. Sample and exclusions.** Winning Arguments, Tan et al. (2016). Frozen MiniLM and independently distilled G52 appraisals. 6,369 replies by 3,901 writers across 1,418 high-conflict threads. Both outcomes have at least 11 writers. Keep each thread in one of five folds.

**3. Calibration.** 300 calibration worlds. 100 of 100 shifts passed and the first 20 medium signals were recovered. Solver discrepancy 5.19e-9. Fixed residual intervention discrepancy below 3.5e-15. 2,000 whole-thread draws. No Holm slot for this description.

**4. Result.** **Description.** Plain log loss .299166 was lowest. The 38 scores beat the full vector by .012943 nats but trailed plain by .023757. Hybrid minus full was −.000223 nats. The residual failed the .005 threshold.

| Held difference | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| hybrid-full | -0.0002227066 | -0.001702002 | 0.001303862 |
| scores-plain | -0.02375746 | -0.02916229 | -0.01859823 |
| hybrid-plain | -0.03692338 | -0.04389746 | -0.0301396 |
| rank38-plain | -0.02524476 | -0.03051096 | -0.01999328 |
| full-plain | -0.03670067 | -0.04369376 | -0.03025173 |
| hybrid-scores | -0.01316592 | -0.01841014 | -0.008069589 |
| scores-full | 0.01294321 | 0.008028193 | 0.01813723 |
| fixed | -0.002342819 | -0.002438674 | -0.002242876 |
| reprojected | -0.002098698 | -0.002284318 | -0.001915709 |

**5. Competing explanations.** The plain arm alone includes reply order. Last two rows are probability changes for a one-SD RAGE increase, holding the residual fixed or recomputing it. Other rows are nats.

**6. Engine decision.** No residual naming or transfer win. Check whether adding the plain covariates to each arm changes the interpretation.

**7. Scope.** Selected conflict threads on one forum. Neither a model perturbation nor an award establishes conflict resolution.

[TP258-in-domain.json](../../../docs/exchange/r45/dec23a/results/TP258-in-domain.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
