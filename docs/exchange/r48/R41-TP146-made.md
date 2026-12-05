# R41-TP146-made · Can the vote operator recover planted marks in constructed battles?

**1. Question and prediction.** Can the vote operator recover planted marks in constructed battles? Check prompt and reply marks, tied votes and the registered warmth-adjusted fit.

**2. Source and size.** Class P. Constructed public preflight fixture plus registered synthetic responses. 2,000 simulated battles, 568 ties and zero human participants.

**3. Registered quantities.**

| Mark | Log odds | 95% lower | 95% upper | Passes / 200 shuffled |
| --- | --- | --- | --- | --- |
| agree | 0.3090747 | 0.03113606 | 0.6022204 | 5 |
| handover | 0.3697806 | 0.1485547 | 0.6054612 | 5 |
| praise | 0.20563 | 0.01669188 | 0.4166822 | 1 |

**4. Verdict.** **constructed check passed.** All planted text flags reproduced. The three estimated log odds were positive on this fixture.

**5. Limit.** Real battle votes and reader agreement are still required. Sharma et al. (2023, revised 2025) found that agreement with the user can influence preference. The present constructed check measures the operator.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP146-made.json](../../../docs/exchange/r41/block-04/results/TP146-made.json) · [w39_week41_votes.py](../../../scripts/w39_week41_votes.py) · [Report builder](../../../scripts/r48_reports.py)
