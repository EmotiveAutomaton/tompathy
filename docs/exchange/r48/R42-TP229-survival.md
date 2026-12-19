# R42-TP229-survival · How much selected text is still present after fifty edits?

**1. Question and prediction.** How much selected text is still present after fifty edits? Count literal survival above or equal to 80% at each clock.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 5,699 selections and 1,635 dismissals. 7,867 other sizes, 1,547 ambiguous, 62 ignored and 45 duplicate records excluded. Elapsed 0.238 seconds.

**3. Registered quantities.**

| selection | clock | inserted | observed | censored | removed | partial | mean retained | at least 80% | lower | upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 5 | 5699 | 5641 | 58 | 41 | 1019 | 0.9719071 | 5447 | 0.9557817 | 0.9659589 |
| all | 20 | 5699 | 5624 | 75 | 54 | 1078 | 0.964678 | 5365 | 0.9413932 | 0.9545534 |
| all | 50 | 5699 | 5565 | 134 | 62 | 1093 | 0.9593061 | 5257 | 0.9224425 | 0.9459554 |
| all | end | 5699 | 5699 | 0 | 100 | 1242 | 0.9477396 | 5306 | 0.9310405 | 0.9310405 |
| accept | 5 | 4385 | 4327 | 58 | 1 | 25 | 0.998426 | 4319 | 0.9849487 | 0.9981756 |
| accept | 20 | 4385 | 4317 | 68 | 4 | 36 | 0.9968427 | 4301 | 0.9808438 | 0.9963512 |
| accept | 50 | 4385 | 4274 | 111 | 7 | 42 | 0.9957322 | 4254 | 0.9701254 | 0.995439 |
| accept | end | 4385 | 4385 | 0 | 21 | 127 | 0.9899333 | 4336 | 0.9888255 | 0.9888255 |
| edit | 5 | 1314 | 1314 | 0 | 40 | 994 | 0.8845803 | 1128 | 0.8584475 | 0.8584475 |
| edit | 20 | 1314 | 1307 | 7 | 50 | 1042 | 0.8584386 | 1064 | 0.8097412 | 0.8150685 |
| edit | 50 | 1314 | 1291 | 23 | 55 | 1051 | 0.8387137 | 1003 | 0.7633181 | 0.7808219 |
| edit | end | 1314 | 1314 | 0 | 79 | 1115 | 0.8069334 | 970 | 0.738204 | 0.738204 |

**4. Verdict.** **Description.** 5,257 met the threshold at 50 operations. With 134 censored, the possible share spans 92.24% to 94.60%.

**5. Limit.** End-of-session loss of any amount differs from complete removal. Selection and editing were observed. Alternative outcomes and endorsement are unknown. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-survival.json](../../../docs/exchange/r42/dec19c/block-169/results/TP229-survival.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_choice.py](../../../scripts/w39_dec19c_choice.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-169/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
