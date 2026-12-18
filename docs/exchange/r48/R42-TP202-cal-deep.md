# R42-TP202-cal-deep · How large a planted link can the contrast recover?

**1. Question and prediction.** How large a planted link can the contrast recover? The contrast should carry information about reported intensity beyond length.

**2. Source and size.** Class P. Constructed worlds following the two TP188 sample layouts. 18 cells of 100 trials. 1,440 additional trials in 3430.010 seconds.

**3. Registered quantities.**

| Layout | Signal | Trials | Met | Void | Median gain | 95th percentile |
| --- | --- | --- | --- | --- | --- | --- |
| shame | noise | 100 | 1 | 0 | -0.007183161 | 0.03335657 |
| shame | common | 100 | 0 | 0 | -0.01064765 | 0.02371985 |
| shame | typical | 100 | 2 | 0 | -0.007865137 | 0.01845742 |
| shame | length | 100 | 4 | 0 | -0.008545055 | 0.03638277 |
| shame | 0.1 | 100 | 68 | 0 | 0.0723742 | 0.1036431 |
| shame | 0.15 | 100 | 100 | 0 | 0.127063 | 0.1610147 |
| shame | 0.2 | 100 | 100 | 0 | 0.1801896 | 0.2079262 |
| shame | 0.3 | 100 | 100 | 0 | 0.2773507 | 0.3074749 |
| shame | own | 100 | 100 | 0 | 0.1590654 | 0.2262181 |
| anger | noise | 100 | 0 | 0 | -0.003265676 | 0.01304132 |
| anger | common | 100 | 0 | 0 | -0.005017555 | 0.003541923 |
| anger | typical | 100 | 0 | 0 | -0.00350452 | 0.005542637 |
| anger | length | 100 | 0 | 0 | -0.005322296 | 0.007169805 |
| anger | 0.1 | 100 | 12 | 0 | 0.03303192 | 0.04592433 |
| anger | 0.15 | 100 | 95 | 0 | 0.06692742 | 0.08646751 |
| anger | 0.2 | 100 | 100 | 0 | 0.1094173 | 0.1245158 |
| anger | 0.3 | 100 | 100 | 0 | 0.2030821 | 0.2224604 |
| anger | own | 100 | 96 | 0 | 0.100057 | 0.1409056 |

**4. Verdict.** **calibration.** Recovery rose on both layouts. Both reached 80% at .15. The margin rose from .025688 to .036383. The own-only signal met the rule in 100 of 100 shame trials and 96 of 100 anger trials. The five saved classifications stand.

**5. Limit.** Intensity is one retrospective answer. A contrast can perform well on the strength of the own channel alone. IW retains all 20 saved trials per cell and adds 80. Use the larger of the original and enlarged control margins. The recovery criterion scales from 16 of 20 to 80 of 100. Use 50 rotations per trial. Pool the largest 95th percentile across control cells on both layouts. Read the own-only condition separately.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP202-cal-deep.json](../../../docs/exchange/r42/block-131/results/TP202-cal-deep.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_contrast.py](../../../scripts/w39_week42_r45_contrast.py) · [R42-TP202-cal.md](../../../docs/exchange/r48/R42-TP202-cal.md) · [DEEP.md](../../../docs/exchange/r42/block-131/DEEP.md) · [Report builder](../../../scripts/r48_reports.py)
