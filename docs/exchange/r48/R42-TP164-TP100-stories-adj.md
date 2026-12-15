# R42-TP164-TP100-stories-adj · Where do the story transfer gains fall among rotated directions?

**1. Question and prediction.** Where do the story transfer gains fall among rotated directions? Each draw jointly rotates the original channel directions. The ridge rules fit chat and score held-out story sentences with the parent's selected single need held fixed for its direction comparison.

**2. Source and size.** Class P. EmpatheticDialogues (noncommercial research) for training and Hippocorpus recalled story sentences for evaluation. No imagined stories entered. 24,850 training texts and 25,910 marked sentences from 2,654 writers. No missing plain controls. Each channel uses its original eligible cases.

**3. Registered quantities.**

| Reader | Channel | Comparison | Gain | Lower 95% | Upper 95% | Position |
| --- | --- | --- | --- | --- | --- | --- |
| B | CARE | SEV_NONE | 0.0705523 | 0.00921738 | 0.1873585 | inside |
| B | CARE | SEV_ONE | 0.05035059 | 0.00629456 | 0.1751668 | inside |
| B | DISGUST | SEV_NONE | 0.01589999 | -0.001717892 | 0.2029069 | inside |
| B | DISGUST | SEV_ONE | 0.009689046 | -0.003402799 | 0.1625474 | inside |
| B | FEAR | SEV_NONE | 0.08850484 | 0.003725226 | 0.180396 | inside |
| B | FEAR | SEV_ONE | 0.008081079 | -0.002434674 | 0.139598 | inside |
| B | LUST | SEV_NONE | 0.02428426 | 0.002053563 | 0.2072786 | inside |
| B | LUST | SEV_ONE | 0.02054917 | -0.004646438 | 0.1946111 | inside |
| B | PLAY | SEV_NONE | 0.006587593 | 0.005759669 | 0.1645784 | inside |
| B | PLAY | SEV_ONE | -0.001883865 | 0.003050095 | 0.1292703 | below |
| B | PRIDE | SEV_NONE | 0.02365636 | 0.003783464 | 0.1758809 | inside |
| B | PRIDE | SEV_ONE | 0.01347279 | 0.001425653 | 0.1283435 | inside |
| B | RAGE | SEV_NONE | 0.01329444 | 0.001143343 | 0.1892214 | inside |
| B | RAGE | SEV_ONE | 0.01025723 | 0.004091122 | 0.1857665 | inside |
| B | SADNESS | SEV_NONE | 0.04011339 | 0.004502072 | 0.2058889 | inside |
| B | SADNESS | SEV_ONE | 0.002577782 | -0.001973057 | 0.1305303 | inside |
| B | SEEKING | SEV_NONE | 0.0243301 | 0.003005611 | 0.1804668 | inside |
| B | SEEKING | SEV_ONE | 0.01167986 | 0.003799506 | 0.1484374 | inside |
| B | SHAME | SEV_NONE | 0.0118764 | 0.003331684 | 0.1939306 | inside |
| B | SHAME | SEV_ONE | 0.008377714 | -0.0005577764 | 0.1650359 | inside |
| W | CARE | SEV_NONE | 0.02425273 | 0.00377356 | 0.1855208 | inside |
| W | CARE | SEV_ONE | 0.02120709 | -0.002225232 | 0.1548999 | inside |
| W | DISGUST | SEV_NONE | 0.01729448 | -0.008077196 | 0.1882414 | inside |
| W | DISGUST | SEV_ONE | 0.001697838 | -0.002977577 | 0.1582471 | inside |
| W | FEAR | SEV_NONE | 0.09957429 | 0.00643431 | 0.1845945 | inside |
| W | FEAR | SEV_ONE | 0.002350185 | -0.004484369 | 0.1377652 | inside |
| W | LUST | SEV_NONE | 0.008193454 | -0.001195831 | 0.1979517 | inside |
| W | LUST | SEV_ONE | 0.01320127 | -0.003834981 | 0.1739181 | inside |
| W | PLAY | SEV_NONE | 0.01522901 | 0.002970099 | 0.1610175 | inside |
| W | PLAY | SEV_ONE | 0.01093342 | -0.002042661 | 0.1268859 | inside |
| W | PRIDE | SEV_NONE | 0.02364376 | -0.004731411 | 0.1747867 | inside |
| W | PRIDE | SEV_ONE | 0.01421126 | -0.002259733 | 0.1268329 | inside |
| W | RAGE | SEV_NONE | 0.01156971 | -0.006044246 | 0.2000004 | inside |
| W | RAGE | SEV_ONE | 0.002081491 | -0.003164786 | 0.1540754 | inside |
| W | SADNESS | SEV_NONE | 0.0657314 | -0.002223559 | 0.1980038 | inside |
| W | SADNESS | SEV_ONE | 0.007931472 | -0.006316877 | 0.109066 | inside |
| W | SEEKING | SEV_NONE | 0.03338974 | 0.001602245 | 0.1810185 | inside |
| W | SEEKING | SEV_ONE | 0.002919953 | -0.004216169 | 0.1373938 | inside |
| W | SHAME | SEV_NONE | 0.004243948 | 0.0007645548 | 0.1834578 | inside |
| W | SHAME | SEV_ONE | -0.003205052 | -0.00351549 | 0.1524981 | inside |

**4. Verdict.** **direction control.** Across 40 descriptive comparisons, 0 were above and 1 below the rotation band.

**5. Limit.** Direction controls do not estimate uncertainty over a population of writers. The comparison preserves the observed selection of the single need.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP164-TP100-stories-adj.json](../../../docs/exchange/r42/block-77/results/TP164-TP100-stories-adj.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-77/QUESTIONS.md) · [w39_week42_key_adjustment.py](../../../scripts/w39_week42_key_adjustment.py) · [R39-TP100-stories.md](../../../docs/exchange/r48/R39-TP100-stories.md) · [Report builder](../../../scripts/r48_reports.py)
