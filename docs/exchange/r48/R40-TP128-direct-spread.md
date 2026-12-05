# R40-TP128-direct-spread · Does spread across nine writer ratings track spread across the reader’s judgments?

**1. Question and prediction.** Does spread across nine writer ratings track spread across the reader’s judgments? Compare the nine named scales across people using separate reader B and W estimates.

**2. Source and size.** Class P. Real World Worry Waves, CC BY 4.0. Each writer contributes once. Average the two reader forms within wave, then the three waves equally for each named scale. Take the population standard deviation across nine scale means. Require complete truth and both forms in all three waves for each reader separately. 6,693 long and short reports from 1,152 writers before filtering.

**3. Registered quantities.**

| Reader | Writers | Excluded | Original Spearman | Original 95% writer interval | Valid resamples | Spearman with exact ties |
| --- | --- | --- | --- | --- | --- | --- |
| B | 964 | 188 | 0.2987 | [0.2369, 0.3604] | 2000 | 0.2986 |
| W | 964 | 188 | 0.2734 | [0.2139, 0.3343] | 2000 | 0.2734 |

An independent calculation ranked the integer numerator of the nine-scale variance. Floating-point standard deviations can separate mathematically equal spreads. Both implementations give the same estimates to three decimal places.

**4. Verdict.** **descriptive.** The exact-tie estimates were 0.299 for B and 0.273 for W on the same 964 writers.

**5. Limit.** A wide spread can reflect scale use. Direct reader judgments have no rotatable head. Seven named scales have fixed matches and two lack them. The nine-head rotated comparison remains unavailable.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP128-direct-spread.json](../../../docs/exchange/r40/block-36/results/TP128-direct-spread.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_spread.py](../../../scripts/w39_leg40_spread.py) · [w39_worry_followup.py](../../../scripts/w39_worry_followup.py) · [spread-verification.json](../../../docs/exchange/r40/block-36/spread-verification.json) · [Report builder](../../../scripts/r48_reports.py)
