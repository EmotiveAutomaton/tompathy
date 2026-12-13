# R42-TP173-bind-coso · Which measured settings does this source supply for the added-skill calibration?

**1. Question and prediction.** Which measured settings does this source supply for the added-skill calibration? Fit the standardized score on log length and signed reader pleasantness. Use the median over scores and adjust the pleasantness weight for measured reader agreement.

**2. Source and size.** Class P. CoSoWELL Release 2 narratives and surveys. 3 score(s). The first binding used 1,260 complete cases at the median score.

**3. Registered quantities.**

| Outcome | Complete cases in fit | Length coefficient | Pleasantness coefficient |
| --- | --- | --- | --- |
| contact | 1261 | 0.04480211 | 0.05581993 |
| loneliness | 1260 | -0.02493137 | -0.1543051 |
| network | 1259 | -0.001792477 | 0.05454574 |

**4. Verdict.** **source bound.** The measured agreement was 0.964396. The signed pleasantness and length weights were 0.055543 and -0.001792. The supplied simulation rejects a negative weight.

**5. Limit.** These coefficients describe the calibration design. A source margin requires a completed simulation at the registered score count. Original held-out comparison and separate agreement sample.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP173-bind-coso.json](../../../docs/exchange/r42/block-33/results/TP173-bind-coso.json) · [w39_week42_topup_shapes.py](../../../scripts/w39_week42_topup_shapes.py) · [R42-TP160-coso.md](../../../docs/exchange/r48/R42-TP160-coso.md) · [Report builder](../../../scripts/r48_reports.py)
