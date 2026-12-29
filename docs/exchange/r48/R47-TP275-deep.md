# R47-TP275-deep · Does the minority recovery repeat on 800 fresh panels?

**1. Question and registration.** Does the minority recovery repeat on 800 fresh panels? Preserve the planted minority, with few spurious wins when everyone shares one preference.

**2. Sample and exclusions.** Constructed groups of 114 judges. We kept all 800 original panels and added 3,200 new panels in four conditions. Each of the four conditions uses 1,000 panels. Both the original files and the operator matched their frozen hashes.

**3. Calibration.** Use the original rates. At most 50 false wins, at least 925 recoveries, at least 900 compromises and at most 30 reversals per random mixture.

**4. Result.** **Description.** The method found the minority on all 1,000 panels. It also claimed 49 wins in 1,000 panels with no second preference, just below the limit of 50.

| Event | Original 200 | Next 800 | All 1,000 |
| --- | --- | --- | --- |
| False win | 7 | 42 | 49 |
| Recovered minority | 200 | 800 | 1000 |
| Met both floors | 200 | 800 | 1000 |
| Pooled floor breach | 200 | 800 | 1000 |
| Random reversal, 11 judges | 0 | 0 | 0 |
| Random reversal, 17 judges | 0 | 0 | 0 |

**5. Competing explanations.** Among the new panels alone, the false-win rate was 5.25%. The combined 4.9% is close to the threshold. A favorable point estimate alone is weak evidence.

**6. Engine decision.** The expanded simulation passes the registered rates. Keep the original result separate. No synthesis or personal prediction follows.

**7. Scope.** Nine judges consistently valued a different attribute. They are a constructed group with extensive repeated observations. The comparison cannot establish that real users form such groups.

[TP275-deep.json](../../../docs/exchange/r47/dec28a/results/TP275-deep.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
