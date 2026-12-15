# R42-TP181-R40-TP117-waves · Do the original Worry Waves topic forecasts beat the plain text features?

**1. Question and prediction.** Do the original Worry Waves topic forecasts beat the plain text features? Check all original correlations, preserve folds, then compare forecasts with length and event pleasantness on writers with measured controls. Use 2,000 writer draws and 200 shuffles.

**2. Source and size.** Class P. Real-World Worry Waves. Historical ratings apply to event texts. 1,152 original writers, 511 with observed event pleasantness. Six specifications and 21 outcomes.

**3. Registered quantities.**

| Model | Outcome | Ordinary lead | Lower | Upper | Corrected lead | Lower | Upper | Added skill | Lower | Upper | Source rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both-k16-adjusted | Mean | 0.05744619 | 0.01496679 | 0.09934582 | 0.05596662 | 0.0130494 | 0.09858067 | 0.05800588 | 0.036683 | 0.07821123 | kept |
| both-k16-unadjusted | Mean | 0.08190795 | 0.03608834 | 0.1260333 | 0.08042837 | 0.03393803 | 0.1249147 | 0.06997453 | 0.04220311 | 0.09478295 | kept |
| both-k32-adjusted | Mean | 0.07678058 | 0.03435401 | 0.1198775 | 0.07530101 | 0.03217596 | 0.1190712 | 0.07336164 | 0.04722697 | 0.09614324 | kept |
| both-k32-unadjusted | Mean | 0.09377593 | 0.04643823 | 0.1371377 | 0.09229635 | 0.04457732 | 0.1360621 | 0.07901074 | 0.05129135 | 0.1035183 | kept |
| both-k8-adjusted | Mean | 0.05102005 | 0.004263729 | 0.09776527 | 0.04954048 | 0.002141435 | 0.09679654 | 0.05512855 | 0.0305783 | 0.07732058 | kept |
| both-k8-unadjusted | Mean | 0.02720862 | -0.02438783 | 0.08387801 | 0.02572904 | -0.02627707 | 0.08289011 | 0.04422366 | 0.02042869 | 0.06723172 | undecided |

**4. Verdict.** **kept.** Across 21 outcomes at 16 topics the ordinary lead was 0.05745 (95% interval 0.01497 to 0.09935). The corrected lead was 0.05597 (95% interval 0.01305 to 0.09858). The source rule was kept.

**5. Limit.** All 126 original correlations are checked on their original rows. The control comparison covers the 511 writers with historical event pleasantness. These results do not establish a calibrated added-skill threshold. Round 40 TP117 supplied the forecasts. TP160-waves supplies the source-specific calibration.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-R40-TP117-waves.json](../../../docs/exchange/r42/block-68/results/TP181-R40-TP117-waves.json) · [w39_week42_waves_topics_audit.py](../../../scripts/w39_week42_waves_topics_audit.py) · [TP160-waves.json](../../../docs/exchange/r42/block-08/results/TP160-waves.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-68/QUESTIONS.md) · [TP181-R40-TP117-waves-all-outcomes.csv](../../../docs/exchange/r42/block-68/tables/TP181-R40-TP117-waves-all-outcomes.csv) · [Report builder](../../../scripts/r48_reports.py)
