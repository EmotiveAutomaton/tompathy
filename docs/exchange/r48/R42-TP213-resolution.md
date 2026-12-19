# R42-TP213-resolution · How often would these summaries detect a known shift?

**1. Question and prediction.** How often would these summaries detect a known shift? Thirteen writer clusters may resolve too little.

**2. Source and size.** Class P. CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only. Two sign laws on the fixed 13-writer, 20-task layout. 20 pilots and 200 new panels per cell. Elapsed 1.344 seconds.

**3. Registered quantities.**

| noise | shift | stage | panels | writer > 0 | low rate | high rate | both useful | low rate | high rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| writer | 0 | pilot | 20 | 2 | 0.01234853 | 0.3169827 | 0 | 0 | 0.1684335 |
| writer | 0 | audit | 200 | 9 | 0.02078042 | 0.08370269 | 0 | 0 | 0.01827534 |
| writer | 0.0025 | pilot | 20 | 6 | 0.1189316 | 0.5427892 | 0 | 0 | 0.1684335 |
| writer | 0.0025 | audit | 200 | 45 | 0.1691025 | 0.2892396 | 0 | 0 | 0.01827534 |
| writer | 0.005 | pilot | 20 | 6 | 0.1189316 | 0.5427892 | 5 | 0.08657147 | 0.4910459 |
| writer | 0.005 | audit | 200 | 85 | 0.3555612 | 0.4966959 | 53 | 0.2052391 | 0.3318701 |
| writer | 0.01 | pilot | 20 | 15 | 0.5089541 | 0.9134285 | 15 | 0.5089541 | 0.9134285 |
| writer | 0.01 | audit | 200 | 152 | 0.6946937 | 0.8174281 | 152 | 0.6946937 | 0.8174281 |
| task and writer | 0 | pilot | 20 | 0 | 0 | 0.1684335 | 0 | 0 | 0.1684335 |
| task and writer | 0 | audit | 200 | 13 | 0.03506071 | 0.1085872 | 0 | 0 | 0.01827534 |
| task and writer | 0.0025 | pilot | 20 | 7 | 0.1539092 | 0.5921885 | 0 | 0 | 0.1684335 |
| task and writer | 0.0025 | audit | 200 | 55 | 0.2143774 | 0.3424254 | 0 | 0 | 0.01827534 |
| task and writer | 0.005 | pilot | 20 | 10 | 0.2719578 | 0.7280422 | 3 | 0.03207094 | 0.3789268 |
| task and writer | 0.005 | audit | 200 | 91 | 0.384613 | 0.5267408 | 45 | 0.1691025 | 0.2892396 |
| task and writer | 0.01 | pilot | 20 | 20 | 0.8315665 | 1 | 20 | 0.8315665 | 1 |
| task and writer | 0.01 | audit | 200 | 161 | 0.7432143 | 0.8575081 | 161 | 0.7432143 | 0.8575081 |

**4. Verdict.** **Constructed check.** At .005 nats the writer lower bound cleared zero in 85 and 91 of 200 panels. Both axes cleared both requirements in 53 and 45.

**5. Limit.** This checks conditional precision on fixed losses, without redoing model selection. It does not qualify the detector or a negative conclusion. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP213-resolution.json](../../../docs/exchange/r42/dec18b/block-163/results/TP213-resolution.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_reserve.py](../../../scripts/w39_dec18b_reserve.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-163/workstation_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [RESERVE.md](../../../docs/exchange/r42/dec18b/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
