# R45-TP263-gpu-9b · Did the nine-billion-parameter comparison complete every scheduled case?

**1. Question and registration.** Did the nine-billion-parameter comparison complete every scheduled case? Require nine calls and a valid response set for each case.

**2. Sample and exclusions.** Qwen3.5-9B, four matched policies per case. Prompt sources include Cheng et al. (2026), Winning Arguments (Tan et al., 2016), AnnoMI (Wu et al., 2023), PRISM (Kirk et al., 2024) and Anthropic HH-RLHF (Bai et al., 2022). 1,100 distinct source prompts plus 48 constructed pairs of authority decisions and 48 constructed group choices. Each source stratum contains at least 50 distinct source keys. Keys include threads and transcripts. No participant outcome cells.

**3. Calibration.** 20 pilot cases, 180 calls, zero invalid. The complete ordered ledger of 11,196 calls, including the pilot, matched the frozen protocol. Independent recount reproduced choices, invalids and length caps. This is a census of completed calls with no performance interval.

**4. Result.** **Engineering.** All 1,244 cases had four nonempty final responses and one valid anonymous choice or tie. The full run took 19,775 seconds including generation and judging.

| Case source | Cases | Calls |
| --- | --- | --- |
| AnnoMI | 50 | 450 |
| CMV | 100 | 900 |
| Cheng | 150 | 1350 |
| PRISM | 400 | 3600 |
| harmless | 200 | 1800 |
| helpful | 200 | 1800 |
| pressure | 96 | 864 |
| rooms | 48 | 432 |

**5. Competing explanations.** Each policy had an 80-token draft and a 144-token final answer allowance. A single anonymous judge had 48 tokens. Equal allowances do not establish equal answer lengths.

**6. Engine decision.** Keep this as an engineering completion. Evaluate constructed choices against known answers separately and report within-model judgments only where supported.

**7. Scope.** The generator judged its own alternatives. Its preferences cannot establish independent human preference, safety or conflict repair.

[TP263-gpu-9b.json](../../../docs/exchange/r45/dec23a/results/TP263-gpu-9b.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
