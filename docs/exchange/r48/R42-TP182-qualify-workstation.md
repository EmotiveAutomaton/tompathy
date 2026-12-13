# R42-TP182-qualify-workstation · Did the December 12 operators and the three supplied simulation tables reproduce on this host?

**1. Question and prediction.** Did the December 12 operators and the three supplied simulation tables reproduce on this host? Run the three supplied operator selftests and the full bundle replay on one CPU lane.

**2. Source and size.** Class P. December 12 preflight bundle, workstation. python 3.13.2, numpy 2.5.4, scipy 1.18.1. Three operators and three reference tables.

**3. Registered quantities.**

| Check | Outcome |
| --- | --- |
| blocks | passed |
| diff | passed |
| lead | passed |
| pf_adds.txt | identical (1563 s) |
| pf_diff.txt | identical (216 s) |
| pf_events.txt | identical (1147 s) |

**4. Verdict.** **qualification passed.** All three operator selftests passed and all three simulation tables matched exactly.

**5. Limit.** These are constructed checks. Each study still needs its own source and calibration. The original bundle includes independent reference tables and skips pf_lead, which supplies functions here.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP182-qualify-workstation.json](../../../docs/exchange/r42/block-33/results/TP182-qualify-workstation.json) · [w39_week42_topup.py](../../../scripts/w39_week42_topup.py) · [Report builder](../../../scripts/r48_reports.py)
