# R42-TP181-TP68-meter · Do the original embarrassment forecasts add predictive skill beyond length and pleasantness?

**1. Question and prediction.** Do the original embarrassment forecasts add predictive skill beyond length and pleasantness? Reuse the three original held-out forecasts, writer folds and assigned labels. Compare with each plain-feature specification using 2,000 writer draws and 200 shuffles.

**2. Source and size.** Class P. EmpatheticDialogues, noncommercial research. 24,850 situations from 810 writers, including 740 assigned embarrassment.

**3. Registered quantities.**

| Forecast | Control | Ordinary lead | Lower | Upper | Added skill | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| blend | length | 0.1671425 | 0.1460198 | 0.1872568 | 0.1669297 | 0.146476 | 0.1862076 |
| blend | registered | 0.04753893 | 0.03570665 | 0.05885096 | 0.06782303 | 0.0586949 | 0.0769968 |
| outputs | length | 0.2112716 | 0.1894414 | 0.2322244 | 0.2111052 | 0.1897782 | 0.2319454 |
| outputs | registered | 0.09166802 | 0.08100353 | 0.1020433 | 0.09780247 | 0.08806838 | 0.1075444 |
| vector | length | 0.2369142 | 0.2158177 | 0.2575475 | 0.2368114 | 0.2156852 | 0.2571437 |
| vector | registered | 0.1173106 | 0.1075521 | 0.1271572 | 0.1178055 | 0.1082886 | 0.1275083 |

**4. Verdict.** **uncorrected.** The dedicated vector classifier led length and pleasantness by 0.11731 (95% interval 0.10755 to 0.12716). The output and SHAME–PLAY forecasts also had positive ordinary leads.

**5. Limit.** Ordinary rank-skill and added skill for one assigned word. The paired Q83/G55 reliability and a qualified source margin are unavailable at registration. No corrected or calibrated word is claimed. TP68 and its AUC audit used the same saved forecasts. These differences are in rank correlation.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP68-meter.json](../../../docs/exchange/r42/block-69/results/TP181-TP68-meter.json) · [w39_week42_blend_meter.py](../../../scripts/w39_week42_blend_meter.py) · [QUESTIONS.md](../../../docs/exchange/r42/block-69/QUESTIONS.md) · [R42-TP181-TP68-auc.md](../../../docs/exchange/r48/R42-TP181-TP68-auc.md) · [Report builder](../../../scripts/r48_reports.py)
