# R42-TP160-talk · Do topics and need tags outperform length and pleasantness in predicting Wikipedia administrator status?

**1. Question and prediction.** Do topics and need tags outperform length and pleasantness in predicting Wikipedia administrator status? Compare the original held-out forecasts with length and signed pleasantness in the same five speaker folds. The registered forecast combines 32 topics and need tags. Skill is Spearman rank correlation.

**2. Source and size.** Class P. Wikipedia talk pages distributed through ConvoKit (CC BY-SA 4.0). The outcome is a public administrator flag. 2,948 speakers. Of 190,368 messages, 188,192 had usable answers. Pleasantness was available for 2,945 speakers. Fold-specific imputation retains the other three.

**3. Registered quantities.**

| Quantity | Estimate | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.1751469 | 0.1254678 | 0.2140642 | 0 |
| lead_corrected | 0.1751456 | 0.1253666 | 0.213789 | 0 |
| adds | 0.1723072 | 0.1248293 | 0.2093693 | 1 |

**4. Verdict.** **kept.** The registered word is kept. The corrected lead was 0.17515 (95% interval 0.12537 to 0.21379). Adding topics and tags to the two plain features gained 0.17231 (95% interval 0.12483 to 0.20937). The length-only gain reproduced at .16798. Against nonlinear plain features the ordinary lead was 0.15682 (95% interval 0.10934 to 0.20403). Both the original and corrected rules retain the lead. This result replaces the early word in the five-source count.

**5. Limit.** The outcome is a recorded role. Intervals resample speakers 2,000 times with fixed forecasts. Shared reader errors can weaken the correction. Topics alone had a corrected lead of .17760, so the combined result cannot isolate a contribution from tags. TP160-cal-talk supplied margins .028370 and .059904 for the ordinary and corrected lead. The separate TP173 added-skill margin is unavailable because the talk length coefficient is negative. The early estimate of the corrected lead was .17688.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-talk.json](../../../docs/exchange/r42/block-37/results/TP160-talk.json) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [R42-TP160-cal-talk.md](../../../docs/exchange/r48/R42-TP160-cal-talk.md) · [R42-TP160-talk-early.md](../../../docs/exchange/r48/R42-TP160-talk-early.md) · [R42-TP173-cal-talk-census.md](../../../docs/exchange/r48/R42-TP173-cal-talk-census.md) · [R41-TP156-TP141-talk.md](../../../docs/exchange/r48/R41-TP156-TP141-talk.md) · [TP160-talk-panels.csv](../../../docs/exchange/r42/block-37/tables/TP160-talk-panels.csv) · [TP160-talk-replay.csv](../../../docs/exchange/r42/block-37/tables/TP160-talk-replay.csv) · [Report builder](../../../scripts/r48_reports.py)
