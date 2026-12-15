# R42-TP163-TP100-stories · Do several needs help predict story channels after adjusting for length and pleasantness?

**1. Question and prediction.** Do several needs help predict story channels after adjusting for length and pleasantness? The original chat ridge design, folds, single-need selection, penalty and 2,000 held-out writer resamples are retained. Log word count and signed pleasantness enter every rule. All rules use the same complete cases. W read both chat and stories.

**2. Source and size.** Class P. EmpatheticDialogues (noncommercial research) for training and Hippocorpus recalled story sentences for evaluation. No imagined stories entered. 24,850 training texts and 25,910 marked sentences from 2,654 writers. No missing plain controls. Each channel uses its original eligible cases.

**3. Registered quantities.**

| Reader | Channel | Fit texts | Test sentences | Test writers | Several minus none | Lower 95% | Upper 95% | Several minus one | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | CARE | 16739 | 25889 | 2654 | 0.0705523 | 0.06220848 | 0.07896178 | 0.05035059 | 0.04319469 | 0.05766218 |
| B | DISGUST | 16739 | 25889 | 2654 | 0.01589999 | 0.01071164 | 0.02134806 | 0.009689046 | 0.005476644 | 0.01390635 |
| B | FEAR | 16739 | 25889 | 2654 | 0.08850484 | 0.08075653 | 0.09640002 | 0.008081079 | 0.004204566 | 0.01224753 |
| B | LUST | 16739 | 25889 | 2654 | 0.02428426 | 0.01818861 | 0.03051108 | 0.02054917 | 0.01526888 | 0.02612429 |
| B | PLAY | 16739 | 25889 | 2654 | 0.006587593 | -0.0002521802 | 0.01396996 | -0.001883865 | -0.007223543 | 0.003852035 |
| B | PRIDE | 16739 | 25889 | 2654 | 0.02365636 | 0.01842322 | 0.0291211 | 0.01347279 | 0.009806016 | 0.01703522 |
| B | RAGE | 16739 | 25889 | 2654 | 0.01329444 | 0.008973864 | 0.01745564 | 0.01025723 | 0.006384001 | 0.01413222 |
| B | SADNESS | 16739 | 25889 | 2654 | 0.04011339 | 0.03168909 | 0.048751 | 0.002577782 | -0.001957875 | 0.006929333 |
| B | SEEKING | 16739 | 25889 | 2654 | 0.0243301 | 0.01772048 | 0.03104545 | 0.01167986 | 0.006587698 | 0.01724674 |
| B | SHAME | 16739 | 25889 | 2654 | 0.0118764 | 0.006272399 | 0.01716202 | 0.008377714 | 0.004360176 | 0.01234362 |
| W | CARE | 17092 | 25906 | 2654 | 0.02425273 | 0.01692582 | 0.03161603 | 0.02120709 | 0.01466475 | 0.02767637 |
| W | DISGUST | 17092 | 25906 | 2654 | 0.01729448 | 0.01185361 | 0.0229355 | 0.001697838 | -0.002440067 | 0.005900774 |
| W | FEAR | 17092 | 25906 | 2654 | 0.09957429 | 0.09112186 | 0.1081695 | 0.002350185 | -0.0007212324 | 0.005389422 |
| W | LUST | 17092 | 25906 | 2654 | 0.008193454 | 0.002699772 | 0.01348678 | 0.01320127 | 0.00906978 | 0.01726325 |
| W | PLAY | 17092 | 25906 | 2654 | 0.01522901 | 0.008014324 | 0.02242909 | 0.01093342 | 0.007271185 | 0.01464226 |
| W | PRIDE | 17092 | 25906 | 2654 | 0.02364376 | 0.01810461 | 0.02899541 | 0.01421126 | 0.01056381 | 0.0180692 |
| W | RAGE | 17092 | 25906 | 2654 | 0.01156971 | 0.008213849 | 0.01497113 | 0.002081491 | 4.490729e-05 | 0.004159758 |
| W | SADNESS | 17092 | 25906 | 2654 | 0.0657314 | 0.05838186 | 0.07324959 | 0.007931472 | 0.00511971 | 0.01072689 |
| W | SEEKING | 17092 | 25906 | 2654 | 0.03338974 | 0.02628444 | 0.04048053 | 0.002919953 | -0.0001637013 | 0.006055485 |
| W | SHAME | 17092 | 25906 | 2654 | 0.004243948 | -0.0008793681 | 0.009490148 | -0.003205052 | -0.006790954 | 0.00061277 |

**4. Verdict.** **descriptive.** Of 20 comparisons, 18 favored several needs over none and 14 over one. Both readers passed both positive controls.

**5. Limit.** The targets, timing and need marks are model readings. These comparisons cannot establish how the writers felt. The reader panels overlap. The rule is learned on chat only. Story sentences are evaluated without refitting. The unadjusted parent is retained.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP163-TP100-stories.json](../../../docs/exchange/r42/block-77/results/TP163-TP100-stories.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-77/QUESTIONS.md) · [w39_week42_key_adjustment.py](../../../scripts/w39_week42_key_adjustment.py) · [R39-TP100-stories.md](../../../docs/exchange/r48/R39-TP100-stories.md) · [TP163-TP100-stories-skills.csv](../../../docs/exchange/r42/block-77/tables/TP163-TP100-stories-skills.csv) · [Report builder](../../../scripts/r48_reports.py)
