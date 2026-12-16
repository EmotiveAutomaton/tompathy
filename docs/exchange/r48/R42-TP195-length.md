# R42-TP195-length · Does the finished answer win more often on shorter requests?

**1. Question and prediction.** Does the finished answer win more often on shorter requests? Use the original first turn from the source array. Cut quarters by character count over all voted battles in each draw. Ties at a boundary go to the lower quarter. Hold cuts fixed for 2,000 battle resamples per quarter. Add the counts for exact pooled binomial intervals.

**2. Source and size.** Class P. Both original Arena draws on Spark. TP162 and TP179 length-matched pairs with opposite finish marks. 437 and 483 contrasts, 920 pooled. Cut points at 43, 78 and 190 characters in draw one and 42, 77, 185 in draw two.

**3. Registered quantities.**

| Draw | Quarter | Pairs | Finished wins | Share or difference | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- |
| first | 1 | 83 | 61 | 0.7349398 | 0.6385542 | 0.8313253 |
| first | 2 | 112 | 81 | 0.7232143 | 0.6428571 | 0.8125 |
| first | 3 | 126 | 105 | 0.8333333 | 0.7619048 | 0.8968254 |
| first | 4 | 116 | 85 | 0.7327586 | 0.6549569 | 0.8103448 |
| first | Short minus long | 437 | — | 0.002181138 | -0.1253012 | 0.1279004 |
| second | 1 | 81 | 61 | 0.7530864 | 0.654321 | 0.8395062 |
| second | 2 | 124 | 87 | 0.7016129 | 0.6209677 | 0.7822581 |
| second | 3 | 147 | 116 | 0.7891156 | 0.7277211 | 0.8503401 |
| second | 4 | 131 | 102 | 0.778626 | 0.7099237 | 0.8473282 |
| second | Short minus long | 483 | — | -0.02553953 | -0.1490081 | 0.08964047 |
| pooled | 1 | 164 | 122 | 0.7439024 | 0.6699975 | 0.8087729 |
| pooled | 2 | 236 | 168 | 0.7118644 | 0.6495458 | 0.7687727 |
| pooled | 3 | 273 | 221 | 0.8095238 | 0.7578389 | 0.8543483 |
| pooled | 4 | 247 | 187 | 0.757085 | 0.6986729 | 0.8092137 |

**4. Verdict.** **description.** Shortest minus longest was +.002 in the first draw and −.026 in the second. Both intervals include zero.

**5. Limit.** Length is a crude proxy for clarity. Three and two unparseable requests entered the respective winner cut calculations as zero length. Clarity marks remain gated. The pooled finished side won 698 of 920 contrasts. This description carries no verdict.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP195-length.json](../../../docs/exchange/r42/block-94/results/TP195-length.json) · [w39_week42_r44_inputs.py](../../../scripts/w39_week42_r44_inputs.py) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [Report builder](../../../scripts/r48_reports.py)
