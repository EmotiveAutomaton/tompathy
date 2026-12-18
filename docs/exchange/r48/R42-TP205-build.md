# R42-TP205-build · Can the corner and strength thirds be selected without seeing held writers?

**1. Question and prediction.** Can the corner and strength thirds be selected without seeing held writers? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. enVENT, TP187-build and TP188 events. Five writer folds and a final full training set. 6,600 events by 2,379 writers. 0.300 seconds.

**3. Registered quantities.**

| Fold | Feeling | Train positives | Third | Shared with strong | Held positives |
| --- | --- | --- | --- | --- | --- |
| 0 | anger | 439 | 146 | 84 | 111 |
| 0 | fear | 448 | 149 | 69 | 102 |
| 0 | sadness | 432 | 144 | 60 | 118 |
| 0 | disgust | 444 | 148 | 71 | 106 |
| 0 | shame | 233 | 77 | 40 | 42 |
| 1 | anger | 454 | 151 | 87 | 96 |
| 1 | fear | 446 | 148 | 71 | 104 |
| 1 | sadness | 454 | 151 | 59 | 96 |
| 1 | disgust | 463 | 154 | 72 | 87 |
| 1 | shame | 217 | 72 | 39 | 58 |
| 2 | anger | 425 | 141 | 81 | 125 |
| 2 | fear | 439 | 146 | 62 | 111 |
| 2 | sadness | 434 | 144 | 64 | 116 |
| 2 | disgust | 440 | 146 | 72 | 110 |
| 2 | shame | 221 | 73 | 38 | 54 |
| 3 | anger | 451 | 150 | 90 | 99 |
| 3 | fear | 433 | 144 | 72 | 117 |
| 3 | sadness | 438 | 146 | 61 | 112 |
| 3 | disgust | 421 | 140 | 66 | 129 |
| 3 | shame | 205 | 68 | 36 | 70 |
| 4 | anger | 431 | 143 | 78 | 119 |
| 4 | fear | 434 | 144 | 64 | 116 |
| 4 | sadness | 442 | 147 | 58 | 108 |
| 4 | disgust | 432 | 144 | 69 | 118 |
| 4 | shame | 224 | 74 | 35 | 51 |
| 5 | anger | 550 | 183 | 104 | 0 |
| 5 | fear | 550 | 183 | 86 | 0 |
| 5 | sadness | 550 | 183 | 87 | 0 |
| 5 | disgust | 550 | 183 | 90 | 0 |
| 5 | shame | 275 | 91 | 45 | 0 |

**4. Verdict.** **description.** All five folds keep writers disjoint. Full training uses 183 positive examples per third for four feelings and 91 for shame.

**5. Limit.** A split check cannot establish that a corner predicts intensity. Calibration precedes testing. Fold 5 trains on the full source for transfer. Inside each training roster recompute TP187 distances with five writer folds on the 20 non-intensity, non-relevance ratings. Use the largest mean distance to other centres. Pick the same number by intensity or seeded random sampling. Fix the all-events logistic penalty at 1 for every comparison. A constructed direction and the disjointness checks passed.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP205-build.json](../../../docs/exchange/r42/block-123/results/TP205-build.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [build45A-plan.json](../../../docs/exchange/r42/block-123/build45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_heads.py](../../../scripts/w39_week42_r45_heads.py) · [w39_week42_r45_first.py](../../../scripts/w39_week42_r45_first.py) · [Report builder](../../../scripts/r48_reports.py)
