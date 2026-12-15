# R42-TP181-TP68-auc · How well does the embarrassment classifier distinguish the assigned word beyond plain text features?

**1. Question and prediction.** How well does the embarrassment classifier distinguish the assigned word beyond plain text features? Compare each original forecast with held-out logistic predictions from log(1 + word count) and G55 signed pleasantness in the same five writer folds. Reproduce all 33 original AUCs and intervals, and all 45 pair scores. Estimate differences in 2,000 paired writer resamples.

**2. Source and size.** Class P. EmpatheticDialogues, CC BY-NC 4.0. 24,850 situations, 810 writers and 740 assigned embarrassed situations. Sixteen assigned words in the full table.

**3. Registered quantities.**

| Word | Model | Plain AUC | Original AUC | Difference | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- |
| embarrassed | blend | 0.7562367 | 0.8367661 | 0.08052944 | 0.06186844 | 0.1004925 |
| embarrassed | outputs | 0.7562367 | 0.9117117 | 0.1554751 | 0.1386674 | 0.1740022 |
| embarrassed | vector | 0.7562367 | 0.9552613 | 0.1990246 | 0.1837074 | 0.2145742 |

**4. Verdict.** **plain AUC exceeded for embarrassment.** The dedicated head scored .9553 AUC against .7562 for length and pleasantness, a difference of .1990 [.1837, .2146]. The SHAME–PLAY pair remained second of 45.

**5. Limit.** This compares answer discrimination for the assigned feeling word. The common plain comparison cannot change the ordering of the 45 pairs. No new trajectory or calibrated rank-correlation verdict is estimated. The original comparison against the strongest other word and the timing result retain their original dispositions.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP68-auc.json](../../../docs/exchange/r42/block-68/results/TP181-TP68-auc.json) · [TP68.md](../../../docs/exchange/r48/TP68.md) · [QUESTIONS.md](../../../docs/exchange/r42/block-68/QUESTIONS.md) · [w39_week42_blend_plain.py](../../../scripts/w39_week42_blend_plain.py) · [TP181-TP68-auc-aucs.csv](../../../docs/exchange/r42/block-68/tables/TP181-TP68-auc-aucs.csv) · [Report builder](../../../scripts/r48_reports.py)
