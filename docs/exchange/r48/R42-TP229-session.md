# R42-TP229-session · Does counting earlier sessions equally improve the acceptance forecast?

**1. Question and prediction.** Does counting earlier sessions equally improve the acceptance forecast? Replace display counts with session counts, first keeping the original rate and then averaging rates equally across sessions.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 6,646 eligible displays across 42 writers and 20 prompts. Same 688 exclusions as the parent. Elapsed 1.140 seconds.

**3. Registered quantities.**

| subset | rival | candidate | displays | writers | prompts | rival loss | candidate loss | writer gain | lo | hi | prompt gain | lo task | hi task | drop min | drop max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | displays | sessions | 6646 | 42 | 20 | 0.5040571 | 0.5098617 | -0.001663124 | -0.0103727 | 0.008509015 | -0.006246014 | -0.010824 | -0.001474063 | -0.002891785 | 0.0002476072 |
| all | displays | reduced | 6646 | 42 | 20 | 0.5040571 | 0.5052109 | -0.002923892 | -0.009841943 | 0.003571091 | -0.001550741 | -0.005623981 | 0.002769261 | -0.004593139 | -0.000658817 |
| all | reduced | sessions | 6646 | 42 | 20 | 0.5052109 | 0.5098617 | 0.001260768 | -0.002926111 | 0.006746128 | -0.004695273 | -0.006873886 | -0.002609788 | 0.0007304833 | 0.001701354 |

**4. Verdict.** **Description.** Displays uses full history. Reduced uses the session count at the display rate. Sessions also weights each session equally. Gains in nats favor the candidate. Intervals use 2,000 writer and prompt draws.

**5. Limit.** Observed menus only. Session frequency may reflect task or opportunity. No value or benefit claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-session.json](../../../docs/exchange/r42/dec19c/block-214/results/TP229-session.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_support.py](../../../scripts/w39_dec19c_support.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-214/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [SUPPORT.md](../../../docs/exchange/r42/dec19c/SUPPORT.md) · [Report builder](../../../scripts/r48_reports.py)
