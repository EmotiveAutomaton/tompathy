# R42-TP181-TP39-disjoint · Do writer tag patterns repeat when the assigned feeling words never overlap?

**1. Question and prediction.** Do writer tag patterns repeat when the assigned feeling words never overlap? Split the 32 words using the fixed TP62 order. Remove word averages excluding the writer and clear length and tone out of fold within each half. Compare the 19-tag average to .15 with a positive lower bound. Use W first. B and the mean test sensitivity. The prediction columns are separate comparisons against plain features.

**2. Source and size.** Class P. EmpatheticDialogues, noncommercial research. 336 writers with 12234 and 11594 situations on the two sides. 0 of 336 omitted. Each interval uses 2,000 whole-writer draws.

**3. Registered quantities.**

| Control | Repeat correlation | Lower 95% | Upper 95% | Reference | Prediction lead | Lower 95% | Upper 95% | Adds | Lower 95% | Upper 95% | Lead / 200 | Adds / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | 0.2571142 | 0.2176446 | 0.2978017 | kept | 0.248093 | 0.2031748 | 0.2798078 | 0.2086531 | 0.1700972 | 0.2351894 | 0 | 0 |
| W | 0.2564452 | 0.2174032 | 0.2970057 | kept | 0.25452 | 0.2063821 | 0.2849162 | 0.2128265 | 0.1719456 | 0.2374061 | 0 | 2 |
| mean | 0.2566745 | 0.2174691 | 0.2970277 | kept | 0.2536149 | 0.2064747 | 0.2843616 | 0.2121481 | 0.1726996 | 0.2373289 | 0 | 2 |

**4. Verdict.** **exploratory.** Adjusted repeatability was W 0.25645 (kept), B 0.25711 (kept), mean 0.25667 (kept). All three classifications agreed.

**5. Limit.** One split of the feeling words in one collection. This is a check across prompts. It gives no writer identification or trait claim. The original W comparison gave .28915 and allowed assigned words to recur on both sides.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP39-disjoint.json](../../../docs/exchange/r42/block-90/results/TP181-TP39-disjoint.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-90/QUESTIONS.md) · [R42-TP181-TP39.md](../../../docs/exchange/r48/R42-TP181-TP39.md) · [w39_week42_repeat_audit.py](../../../scripts/w39_week42_repeat_audit.py) · [Report builder](../../../scripts/r48_reports.py)
