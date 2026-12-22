# R43-TP238-cal · Does the switching tournament distinguish discrete regimes from smooth drift?

**1. Question and prediction.** Does the switching tournament distinguish discrete regimes from smooth drift? At most ten false calls, rising detection and at least eight of ten at separation 1.5.

**2. Source and size.** Class P. Synthetic sequences using development lengths, gaps and lag estimates from the ConvoKit Wikipedia Talk Corpus, CC BY-SA 4.0. 500 simulated writers per set. One excluded pilot then 220 sets, with a fresh method and size choice in each.

**3. Registered quantities.**

| World | Stay | Separation | Sets | Mode calls |
| --- | --- | --- | --- | --- |
| Student | 0 | 0 | 50 | 0 |
| Smooth | 0 | 0 | 50 | 50 |
| Two | 0.9 | 0.5 | 10 | 0 |
| Two | 0.9 | 1 | 10 | 10 |
| Two | 0.9 | 1.5 | 10 | 10 |
| Two | 0.97 | 0.5 | 10 | 9 |
| Two | 0.97 | 1 | 10 | 10 |
| Two | 0.97 | 1.5 | 10 | 10 |
| Three | 0.9 | 0.5 | 10 | 0 |
| Three | 0.9 | 1 | 10 | 10 |
| Three | 0.9 | 1.5 | 10 | 10 |
| Three | 0.97 | 0.5 | 10 | 2 |
| Three | 0.97 | 1 | 10 | 10 |
| Three | 0.97 | 1.5 | 10 | 10 |

**4. Verdict.** **Description.** Calibration failed. There were 50 false calls in 100 null sets, all on smooth drift. The maximum was 10. The four strongest planted cells each gave 10 of 10. The first separation with at least eight recoveries was 1, .5, 1 and 1, in table order.

**5. Limit.** Sensitivity to planted changes does not establish specificity. No real sequence label or outside comparison follows. The projector used the talk development half and up to 200 steps, pooling lengths. The table cannot establish shortest detectable duration. Pilot 1.835 seconds projected 403.6 seconds. Compare against the Student autoregression and a static mixture. The smooth null uses empirical first-lag correlations. No A7 library was available.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP238-cal.json](../../../docs/exchange/r43/dec21a/results/TP238-cal.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
