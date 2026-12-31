# R49-TP286-bind · Which conflict inputs and mini-model are available on Spark?

**1. Question and registration.** Which conflict inputs and mini-model are available on Spark? Keep all variants of each Cheng scenario together. Use only pinned local model files.

**2. Sample and exclusions.** Cheng Studies 2 and 3, Community, PRISM, XSTest, OR-Bench and open preference resources on Spark. 804 Study 2 rows and 800 Study 3 logs. No missing scenario numbers.

**3. Calibration.** Read only the scenario and opening fields for grouping. Check the release manifest, template and safetensors.

**4. Result.** **Description.** Both studies have just four scenario numbers. The instruction model matches its pinned release.

| Study | Rows | Groups | Distinct openings | Smallest group | Largest group |
| --- | --- | --- | --- | --- | --- |
| S2 | 804 | 4 | 4 | 196 | 206 |
| S3 | 800 | 4 | 792 | 198 | 205 |

**5. Competing explanations.** Repeated wording does not define a new scenario. Four groups cannot populate five Cheng-only folds.

**6. Engine decision.** Use mixed-source folds without splitting a Cheng scenario. Check cross-fold prompt overlap before any training.

**7. Scope.** This is a source check. The preference pairs and the pilot each need separate qualification.

[TP286-bind.json](../../../docs/exchange/r49/dec30a/results/TP286-bind.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
