# R42-TP163-TP100-events · Do several marked needs improve held-out channel predictions after adjusting for length and pleasantness?

**1. Question and prediction.** Do several marked needs improve held-out channel predictions after adjusting for length and pleasantness? The original chat ridge design, folds, single-need selection, penalty and 2,000 event-writer resamples are retained. Log word count and signed pleasantness enter every rule. All rules use the same complete cases. W read chat and B read events.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC 4.0, research use) for training and Crowd-enVENT recalled event accounts (CC BY 4.0) for evaluation. 24,850 chat situations and 6,600 held-out events. Each row gives the eligible texts and writers after the original timing and mark exclusions.

**3. Registered quantities.**

| Reader | Channel | Eligible training texts | Eligible events | Event writers | Several minus none | Lower 95% | Upper 95% | Several minus one | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | CARE | 16739 | 4467 | 1846 | 0.07177346 | 0.05738783 | 0.08628716 | 0.03595584 | 0.02478076 | 0.04823115 |
| B | DISGUST | 16739 | 4467 | 1846 | 0.0530418 | 0.04097946 | 0.06536594 | 0.03525637 | 0.02543335 | 0.04503273 |
| B | FEAR | 16739 | 4467 | 1846 | 0.122774 | 0.1055459 | 0.1397142 | 0.02790793 | 0.01796129 | 0.03813331 |
| B | LUST | 16739 | 4467 | 1846 | 0.02253422 | 0.00988506 | 0.03506126 | 0.00235385 | -0.006509857 | 0.01112007 |
| B | PLAY | 16739 | 4467 | 1846 | 0.04696314 | 0.03458646 | 0.05936341 | 0.04183044 | 0.03155285 | 0.05200192 |
| B | PRIDE | 16739 | 4467 | 1846 | 0.06381445 | 0.05121821 | 0.07571952 | 0.03066293 | 0.02271959 | 0.03804629 |
| B | RAGE | 16739 | 4467 | 1846 | 0.01077732 | 0.001738755 | 0.01993707 | -0.001201186 | -0.008165391 | 0.005633408 |
| B | SADNESS | 16739 | 4467 | 1846 | -0.004928044 | -0.02038669 | 0.01058743 | -0.01069681 | -0.02023452 | -0.001190772 |
| B | SEEKING | 16739 | 4467 | 1846 | 0.03336579 | 0.02122262 | 0.04612348 | 0.03414184 | 0.02331975 | 0.04476682 |
| W | CARE | 17092 | 4730 | 1933 | 0.07573872 | 0.0613714 | 0.09010613 | 0.06914552 | 0.05606171 | 0.08210853 |
| W | DISGUST | 17092 | 4730 | 1933 | 0.05603841 | 0.04395332 | 0.0690664 | 0.01244905 | 0.004302192 | 0.0209512 |
| W | FEAR | 17092 | 4730 | 1933 | 0.1013307 | 0.08498949 | 0.1164226 | 0.01185454 | 0.005663712 | 0.01816109 |
| W | LUST | 17092 | 4730 | 1933 | 0.02659895 | 0.01503426 | 0.03780605 | 0.03400971 | 0.02423623 | 0.04441237 |
| W | PLAY | 17092 | 4730 | 1933 | 0.05032006 | 0.0383051 | 0.0617728 | 0.002294547 | -0.004761712 | 0.008970654 |
| W | PRIDE | 17092 | 4730 | 1933 | 0.0518613 | 0.04073481 | 0.06247877 | 0.0229589 | 0.01569547 | 0.03008557 |
| W | RAGE | 17092 | 4730 | 1933 | 0.01940324 | 0.01128483 | 0.02731438 | 0.01109913 | 0.005148585 | 0.01676144 |
| W | SADNESS | 17092 | 4730 | 1933 | 0.01154406 | -0.003238386 | 0.02621844 | -0.001026425 | -0.006746093 | 0.004670465 |
| W | SEEKING | 17092 | 4730 | 1933 | 0.03667436 | 0.02368215 | 0.04952036 | 0.005660075 | -0.001601092 | 0.01251066 |

**4. Verdict.** **descriptive.** Across 18 reader–channel comparisons, 16 several-minus-none intervals and 12 several-minus-one intervals lay wholly above zero. All four original positive controls passed with both plain features present. Both sources had complete comparator values.

**5. Limit.** The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt. SHAME has no active event head; its rule and rotated comparison are undefined. The paired Round 39 TP100-events model supplies the original rule selection and 2,000 held-out writer resamples.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP163-TP100-events.json](../../../docs/exchange/r42/block-26/results/TP163-TP100-events.json) · [w39_week42_key_adjustment.py](../../../scripts/w39_week42_key_adjustment.py) · [R39-TP100-events.md](../../../docs/exchange/r48/R39-TP100-events.md) · [TP163-TP100-events-original-and-adjusted.csv](../../../docs/exchange/r42/block-26/tables/TP163-TP100-events-original-and-adjusted.csv) · [Report builder](../../../scripts/r48_reports.py)
