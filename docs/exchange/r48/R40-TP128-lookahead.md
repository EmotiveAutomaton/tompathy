# R40-TP128-lookahead · Does an opening that looks ahead score higher on worry within the same writer?

**1. Question and prediction.** Does an opening that looks ahead score higher on worry within the same writer? The within-writer slope is positive and above the matched random-head band.

**2. Source and size.** Class P. Blog Authorship Corpus. Q31 timing marks were joined to the saved Q20 worry and random-head scores by original post order and content hash. 500 writers and 10,000 openings with 9,889 distinct contents. Both readers had 31,475 usable judgments on the first 31,476 sentences.

**3. Registered quantities.**

| Panel | Comparison | Writers | Openings | Worry slope [95%] | Null slope band | Worry correlation [95%] | Null correlation band |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fullB | between | 498 | 9960 | 0.0383 [-0.8562, 0.9449] | [-0.0821, 0.0926] | 0.0039 [-0.0871, 0.0963] | [-0.1740, 0.2003] |
| fullB | within | 498 | 9960 | -0.1704 [-0.2756, -0.0705] | [-0.0234, 0.0384] | -0.0330 [-0.0536, -0.0134] | [-0.0667, 0.1064] |
| prefixB | between | 193 | 3860 | 0.9029 [-0.4678, 2.3341] | [-0.0892, 0.1177] | 0.0907 [-0.0478, 0.2342] | [-0.1844, 0.2412] |
| prefixB | within | 193 | 3860 | -0.1671 [-0.3137, -0.0093] | [-0.0219, 0.0389] | -0.0336 [-0.0638, -0.0018] | [-0.0614, 0.1077] |
| prefixW | between | 193 | 3860 | 0.5508 [-0.4114, 1.8424] | [-0.0619, 0.0735] | 0.0744 [-0.0593, 0.2240] | [-0.1818, 0.1951] |
| prefixW | within | 193 | 3860 | -0.1353 [-0.2760, 0.0171] | [-0.0153, 0.0357] | -0.0314 [-0.0638, 0.0042] | [-0.0496, 0.1122] |

fullB excluded 2 of 500 writers. 2 openings lacked complete timing coverage. prefixB excluded 307 of 500 writers. 6,119 openings lacked complete timing coverage. prefixW excluded 307 of 500 writers. 6,119 openings lacked complete timing coverage. Each included writer contributed 20 openings. Slopes give worry units per unit of look-ahead share. The within-writer fit centers both measures by writer. The between-writer fit uses writer means. Intervals use 2,000 whole-writer resamples. Bands are the 2.5th and 97.5th percentiles across 19 Q20 random heads. The aggregate retains their individual slopes and correlations. Correlations compare across output scales.

**4. Verdict.** **descriptive.** Both readers gave negative within-writer estimates. The full B slope was −.1704. The between-writer interval included zero.

**5. Limit.** Weak timing agreement on a prefix of long-running blogs. The 19 Q20 random directions use the tag encoder. Their raw units differ from worry. Timing agreement was .5735 against the .60 confirmation rule.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP128-lookahead.json](../../../docs/exchange/r40/block-25/results/TP128-lookahead.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_lookahead.py](../../../scripts/w39_leg40_lookahead.py) · [Report builder](../../../scripts/r48_reports.py)
