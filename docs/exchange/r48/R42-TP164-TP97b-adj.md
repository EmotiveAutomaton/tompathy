# R42-TP164-TP97b-adj · How do the time-prompt contrasts compare with joint rotated directions?

**1. Question and prediction.** How do the time-prompt contrasts compare with joint rotated directions? Reproduce the frozen readings, rotate all ten heads together 200 times, and repeat the parent statistic with its session strata. Report the central 95% band.

**2. Source and size.** Class P. CoSoWELL Release 2 assigned future and past narratives. 5,888 narratives from 1,506 writers, 2,944 narratives per prompt. 200 joint rotations.

**3. Registered quantities.**

| Channel | Direction | Observed contrast | Band lower | Band upper | Position |
| --- | --- | --- | --- | --- | --- |
| PRIDE | past minus future | 0.05271769 | -0.04247114 | 0.05519464 | inside |
| SADNESS | past minus future | 0.02903463 | -0.08044189 | 0.04077765 | inside |
| SEEKING | future minus past | 0.06778893 | -0.0735973 | 0.06451932 | above |

**4. Verdict.** **descriptive.** After length and pleasantness adjustment, SEEKING exceeded its rotated band. SADNESS and PRIDE fell inside their bands. Their adjusted contrasts were .06779, .02903 and .05272 respectively.

**5. Limit.** This control compares the observed direction with arbitrary directions of the same encoder. The meaning of a named channel requires separate evidence. The rotation statistic uses the parent point estimate, with one resample per draw. The adjustment retains prompt indicators and uses the preceding four writer-disjoint folds. Fifty-seven missing pleasantness values use training-fold means. Reader measurement error remains. The original TP97b contrast and the TP163-TP97b adjusted comparison supply the observed statistics.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP164-TP97b-adj.json](../../../docs/exchange/r42/block-11/results/TP164-TP97b-adj.json) · [w39_week42_time_bands.py](../../../scripts/w39_week42_time_bands.py) · [w39_week42_contrasts.py](../../../scripts/w39_week42_contrasts.py) · [R42-TP163-TP97b.md](../../../docs/exchange/r48/R42-TP163-TP97b.md) · [TP164-TP97b-adj-rotations.csv](../../../docs/exchange/r42/block-11/tables/TP164-TP97b-adj-rotations.csv) · [Report builder](../../../scripts/r48_reports.py)
