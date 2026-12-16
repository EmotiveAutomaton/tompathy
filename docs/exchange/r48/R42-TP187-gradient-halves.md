# R42-TP187-gradient-halves · Does the relationship persist in each half of writers?

**1. Question and prediction.** Does the relationship persist in each half of writers? Estimate each feeling’s average profile on four writer folds and score the fifth. Use twenty standardized features, excluding intensity and importance. Within each feeling hold importance and the other distance measure fixed. Average partial rank correlations by event count. Use 2,000 whole-writer draws with the training profiles held fixed.

**2. Source and size.** Class P. Recalled events with complete ratings across 13 feelings. Nearness is negative Euclidean distance. Split 2,379 writers by the registered key hash. Refit all five folds within each half.

**3. Registered quantities.**

| Panel | Nearness to | Writers | Events | Link | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Matching feeling | 1189 | 3365 | -0.0003239103 | -0.0351983 | 0.03566596 |
| 1 | Other feelings | 1189 | 3365 | -0.1615455 | -0.1922719 | -0.1293441 |
| 2 | Matching feeling | 1190 | 3235 | -0.01372672 | -0.05244359 | 0.0224545 |
| 2 | Other feelings | 1190 | 3235 | -0.1466302 | -0.1826177 | -0.108925 |

**4. Verdict.** **description.** Both matching links are close to zero and both intervals include zero. Greater distance from the other feelings accompanies higher intensity in both halves.

**5. Limit.** The full-sample calibration gives the halves no separate decision. The split checks stability within this panel. The construction recovered the .10 target in 17 of 20 simulations and the .30 target in 14. Recovery did not rise consistently with the target.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP187-gradient-halves.json](../../../docs/exchange/r42/block-105/results/TP187-gradient-halves.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_corners.py](../../../scripts/w39_week42_r44_corners.py) · [w39_week42_r44_gradient.py](../../../scripts/w39_week42_r44_gradient.py) · [R42-TP187-cal.md](../../../docs/exchange/r48/R42-TP187-cal.md) · [Report builder](../../../scripts/r48_reports.py)
