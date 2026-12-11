# R42-TP160-cal-negotiation · How large a negotiation lead can the comparison distinguish?

**1. Question and prediction.** How large a negotiation lead can the comparison distinguish? Use the registered 300-role agreement sample and simulate 2,060 dialogue roles. Three false-kept calls in a null cell close that route.

**2. Source and size.** Class P. Released CaSiNo ordinary negotiation turns. 1,673 paired turns from 300 sampled roles. Twelve simulation conditions with 20 worlds each.

**3. Registered quantities.**

| Simulated roles | Paired text r | Paired role r | Lead margin | Corrected margin | Largest null false-kept count |
| --- | --- | --- | --- | --- | --- |
| 2060 | 0.7148944 | 0.7888914 | 0.077473 | 0.095188 | 0 |

**4. Verdict.** **calibration complete.** The ordinary lead margin was 0.077473 and the corrected margin was 0.095188. Every null condition returned zero false-kept calls in 20 worlds.

**5. Limit.** Roles can share a participant across dialogues. Twenty worlds per condition provide a coarse check, and the readers may share error. The supplied Round 42 noise simulation is the reference.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-cal-negotiation.json](../../../docs/exchange/r42/block-07/results/TP160-cal-negotiation.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [TP160-cal-negotiation-worlds.csv](../../../docs/exchange/r42/block-07/tables/TP160-cal-negotiation-worlds.csv) · [Report builder](../../../scripts/r48_reports.py)
