# R43-TP237-fields · How does the next sentence length vary with each of eight reply ratings?

**1. Question and prediction.** How does the next sentence length vary with each of eight reply ratings? Fit one field at a time with writer centering and the original controls. The gap model allows its own reply-length coefficient in each band.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Only Q80, Q81 and Q93 supply the scores. No job A data entered. 18,775 incidents from 2,526 writers. Each cell gives words per sentence per rating point and a 95% interval from 2,000 whole-writer draws.

**3. Registered quantities.**

| Field | Overall | Under 1 h | 1–24 h | Over 24 h | Short minus long |
| --- | --- | --- | --- | --- | --- |
| Pleasantness | -0.2261 [-0.3188, -0.1339] | -0.3051 [-0.4469, -0.1642] | -0.2640 [-0.3968, -0.1210] | -0.0388 [-0.2169, +0.1309] | -0.2663 [-0.4765, -0.0343] |
| Unpleasantness | +0.2320 [+0.1487, +0.3117] | +0.3171 [+0.1875, +0.4446] | +0.2551 [+0.1134, +0.4004] | -0.0032 [-0.1856, +0.1783] | +0.3203 [+0.0818, +0.5524] |
| Own responsibility | -0.1035 [-0.1793, -0.0190] | -0.1710 [-0.2943, -0.0500] | -0.1293 [-0.2632, -0.0075] | +0.1052 [-0.0524, +0.2728] | -0.2762 [-0.4904, -0.0681] |
| Goal support | -0.1647 [-0.2461, -0.0882] | -0.2069 [-0.3236, -0.0819] | -0.2002 [-0.3350, -0.0662] | -0.0407 [-0.2121, +0.1285] | -0.1661 [-0.3710, +0.0510] |
| Social norms | +0.1025 [+0.0272, +0.1719] | +0.0760 [-0.0423, +0.1949] | +0.0880 [-0.0357, +0.2103] | +0.1582 [-0.0047, +0.3056] | -0.0821 [-0.2826, +0.1422] |
| Other person’s responsibility | +0.1710 [+0.0927, +0.2470] | +0.2969 [+0.1646, +0.4259] | +0.1350 [+0.0061, +0.2646] | -0.0535 [-0.2325, +0.1345] | +0.3504 [+0.1102, +0.5923] |
| Standards | +0.2610 [+0.1516, +0.3702] | +0.3437 [+0.1763, +0.4993] | +0.1894 [+0.0017, +0.3788] | +0.2175 [-0.0188, +0.4577] | +0.1262 [-0.1648, +0.3929] |
| Suddenness | -0.1083 [-0.2425, +0.0260] | -0.0891 [-0.2837, +0.1109] | -0.1309 [-0.3654, +0.1094] | -0.0966 [-0.4055, +0.2228] | +0.0075 [-0.3944, +0.3800] |

**4. Verdict.** **Description.** A one-point increase in rated unpleasantness corresponded to 0.232 more words per sentence. The shortest interval gave +0.317 and the longest −0.003.

**5. Limit.** These are separate descriptive fits with correlated ratings. No additional registered test or correction across fields. The evidence concerns text, not how anyone felt. The registered binary TP237-tempo comparison went against the predicted shortening. This check leaves that result unchanged.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP237-fields.json](../../../docs/exchange/r43/dec21a/results/TP237-fields.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
