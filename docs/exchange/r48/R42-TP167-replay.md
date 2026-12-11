# R42-TP167-replay · Do the supplied simulations reproduce their five published tables?

**1. Question and prediction.** Do the supplied simulations reproduce their five published tables? Run the bundle’s full replay unchanged and compare each output with its supplied table.

**2. Source and size.** Class P. Four constructed simulations from the Round 42 preflight bundle, executed on Spark. Five tables. No human observations.

**3. Registered quantities.**

| Reference table | Comparison |
| --- | --- |
| pf_blocks.txt | Identical |
| pf_lead.txt | Identical |
| pf_lead_cal.txt | Identical |
| pf_rater.txt | Identical |
| pf_rater_cold.txt | Identical |

**4. Verdict.** **all five reproduced.** All five tables matched exactly. The four simulations took 15,437 seconds in total.

**5. Limit.** Reproduction checks implementation and the supplied simulation settings. It supplies no result about people. The reference is the Round 42 implementation thread’s preflight on the same constructed worlds.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP167-replay.json](../../../docs/exchange/r42/block-03/results/TP167-replay.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md) · [Report builder](../../../scripts/r48_reports.py)
