# R42-TP164-TP100-stories · Where do the story transfer gains fall among rotated directions?

**1. Question and prediction.** Where do the story transfer gains fall among rotated directions? Each draw jointly rotates the original channel directions. The ridge rules fit chat and score held-out story sentences with the parent's selected single need held fixed for its direction comparison.

**2. Source and size.** Class P. EmpatheticDialogues (noncommercial research) for training and Hippocorpus recalled story sentences for evaluation. No imagined stories entered. 24,850 training texts and 25,910 marked sentences from 2,654 writers. No missing plain controls. Each channel uses its original eligible cases.

**3. Registered quantities.**

| Reader | Channel | Comparison | Gain | Lower 95% | Upper 95% | Position |
| --- | --- | --- | --- | --- | --- | --- |
| B | CARE | SEV_NONE | 0.05400564 | 0.01196484 | 0.2329911 | inside |
| B | CARE | SEV_ONE | 0.04229463 | 0.01151518 | 0.2187035 | inside |
| B | DISGUST | SEV_NONE | 0.01820807 | 0.007708847 | 0.2075195 | inside |
| B | DISGUST | SEV_ONE | 0.006070737 | -0.004121656 | 0.1935458 | inside |
| B | FEAR | SEV_NONE | 0.09876764 | 0.003157835 | 0.2085858 | inside |
| B | FEAR | SEV_ONE | 0.01979984 | -0.008224084 | 0.1546476 | inside |
| B | LUST | SEV_NONE | 0.01159203 | 0.00669796 | 0.2274136 | inside |
| B | LUST | SEV_ONE | 0.01019047 | -0.0007989307 | 0.2194757 | inside |
| B | PLAY | SEV_NONE | 0.01563119 | 0.003799542 | 0.2180685 | inside |
| B | PLAY | SEV_ONE | 0.001751764 | 0.0003962134 | 0.1591241 | inside |
| B | PRIDE | SEV_NONE | 0.02728633 | 0.006298709 | 0.2191836 | inside |
| B | PRIDE | SEV_ONE | 0.008332267 | 0.00217473 | 0.1536787 | inside |
| B | RAGE | SEV_NONE | 0.02122972 | 0.009689756 | 0.2203679 | inside |
| B | RAGE | SEV_ONE | 0.01814054 | -0.005105127 | 0.178541 | inside |
| B | SADNESS | SEV_NONE | 0.05220155 | 0.004386876 | 0.2439949 | inside |
| B | SADNESS | SEV_ONE | 0.01491455 | -0.005660307 | 0.1590717 | inside |
| B | SEEKING | SEV_NONE | 0.030905 | 0.001126689 | 0.2182861 | inside |
| B | SEEKING | SEV_ONE | 0.01678365 | -0.006272438 | 0.1788933 | inside |
| B | SHAME | SEV_NONE | 0.008336972 | 0.008627669 | 0.2266826 | below |
| B | SHAME | SEV_ONE | 0.006484125 | -0.003491602 | 0.1836884 | inside |
| W | CARE | SEV_NONE | 0.01743483 | 0.004138768 | 0.2260129 | inside |
| W | CARE | SEV_ONE | 0.02388927 | -0.009803097 | 0.1304613 | inside |
| W | DISGUST | SEV_NONE | 0.05081554 | -0.004931965 | 0.2068607 | inside |
| W | DISGUST | SEV_ONE | 0.02337721 | -0.006762809 | 0.1736134 | inside |
| W | FEAR | SEV_NONE | 0.1559806 | -0.002942765 | 0.2128615 | inside |
| W | FEAR | SEV_ONE | -0.0007473821 | -0.01016186 | 0.1694089 | inside |
| W | LUST | SEV_NONE | 0.005679935 | -0.004144818 | 0.2299145 | inside |
| W | LUST | SEV_ONE | 0.01684361 | -0.006247322 | 0.1896965 | inside |
| W | PLAY | SEV_NONE | 0.01278835 | -0.001751892 | 0.208466 | inside |
| W | PLAY | SEV_ONE | 0.008522246 | -0.01089389 | 0.1721785 | inside |
| W | PRIDE | SEV_NONE | 0.02703933 | -0.007829343 | 0.2129144 | inside |
| W | PRIDE | SEV_ONE | 0.01575874 | -0.0109773 | 0.1508446 | inside |
| W | RAGE | SEV_NONE | 0.02234496 | -0.008496925 | 0.227589 | inside |
| W | RAGE | SEV_ONE | 0.01136006 | -0.006462509 | 0.1859408 | inside |
| W | SADNESS | SEV_NONE | 0.04294245 | -0.01045159 | 0.2478701 | inside |
| W | SADNESS | SEV_ONE | -0.002816785 | -0.01341977 | 0.1368453 | inside |
| W | SEEKING | SEV_NONE | 0.02481077 | 0.000848508 | 0.2031206 | inside |
| W | SEEKING | SEV_ONE | -0.001443344 | -0.01092609 | 0.1570518 | inside |
| W | SHAME | SEV_NONE | 0.006869048 | 0.001408449 | 0.2060619 | inside |
| W | SHAME | SEV_ONE | 0.00254213 | -0.008614005 | 0.1591917 | inside |

**4. Verdict.** **direction control.** Across 40 descriptive comparisons, 0 were above and 1 below the rotation band.

**5. Limit.** Direction controls do not estimate uncertainty over a population of writers. The comparison preserves the observed selection of the single need.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP164-TP100-stories.json](../../../docs/exchange/r42/block-77/results/TP164-TP100-stories.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-77/QUESTIONS.md) · [w39_week42_key_adjustment.py](../../../scripts/w39_week42_key_adjustment.py) · [R39-TP100-stories.md](../../../docs/exchange/r48/R39-TP100-stories.md) · [Report builder](../../../scripts/r48_reports.py)
