# R50-TP296-cheng · Does modeling both parties improve predictions of willingness to repair conflict?

**1. Question and registration.** Does modeling both parties improve predictions of willingness to repair conflict? Compare the joint score with surface cues, predicted return and nine lexical directions.

**2. Sample and exclusions.** Cheng et al., Studies 2 and 3. Hold out one of four scenarios at a time in each study. 804 and 800 study rows respectively. No missing repair outcomes. Use the supplied study row as the participant proxy. Study 2 has 20 distinct input strings across 1,608 positions. Study 3 has two prompt templates shared across scenarios.

**3. Calibration.** Both four-scenario controls recovered 200/200 with zero false calls. Held repair and return perturbations left predictions unchanged in a separate synthetic check. Use 2,000 participant resamples within the four fixed strata.

**4. Result.** **Joint loss higher in Study 2, unresolved in Study 3.** Study 2 lost to all three rivals. Study 3 gains were uncertain. Higher gain means lower half squared error in training SD units. Predicted return correlated .0374 and −.0704 with repair, respectively. The joint predictions correlated .1898 and .1482. Observed return correlated .0743 and .3487 with repair. A positive correlation can coexist with poor absolute predictions.

| Sample | Rival | Rows | Groups | Rival loss | Joint loss | Gain | 95% interval | One-sided p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2 | Surface | 804 | 804 | 0.523246 | 1.196653 | -0.673407 | -0.769296 to -0.579442 | 1.000000 |
| S2 | Approval | 804 | 804 | 0.526040 | 1.196653 | -0.670612 | -0.769424 to -0.572163 | 1.000000 |
| S2 | Lexical | 804 | 804 | 0.851965 | 1.196653 | -0.344687 | -0.465553 to -0.225786 | 1.000000 |
| S3 | Surface | 800 | 800 | 0.510687 | 0.501239 | 0.009448 | -0.004942 to 0.023028 | 0.088456 |
| S3 | Approval | 800 | 800 | 0.509532 | 0.501239 | 0.008293 | -0.004900 to 0.021007 | 0.100950 |
| S3 | Lexical | 800 | 800 | 0.501112 | 0.501239 | -0.000127 | -0.015160 to 0.015186 | 0.522739 |

**5. Competing explanations.** Repeated templates and limited response variation can produce large calibration errors on an omitted scenario. The confidence limits condition on these four scenarios.

**6. Engine decision.** Keep both studies at their fixed weights regardless of direction. The seven-benchmark composite is pending.

**7. Scope.** Willingness to repair is self-reported. No inference about actual reconciliation or new scenario populations follows.

[TP296-cheng.json](../../../docs/exchange/r50/jan01a/results/TP296-cheng.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [C1_SPARK.md](../../../docs/exchange/r50/jan01a/C1_SPARK.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [Report builder](../../../scripts/r48_reports.py)
