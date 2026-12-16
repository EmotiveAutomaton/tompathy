# R42-TP187-gradient · Are more intense events closer to their feeling’s average profile?

**1. Question and prediction.** Are more intense events closer to their feeling’s average profile? Estimate each feeling’s average profile on four writer folds and score the fifth. Use twenty standardized features, excluding intensity and importance. Within each feeling hold importance and the other distance measure fixed. Average partial rank correlations by event count. Use 2,000 whole-writer draws with the training profiles held fixed.

**2. Source and size.** Class P. Recalled events with complete ratings across 13 feelings. Nearness is negative Euclidean distance. 6,600 reports by 2,379 writers. The full-sample margin is .020331 and the smallest recovered link is .10.

**3. Registered quantities.**

| Panel | Nearness to | Writers | Events | Link | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- |
| Full | Matching feeling | 2379 | 6600 | -0.00674018 | -0.03212354 | 0.01869865 |
| Full | Other feelings | 2379 | 6600 | -0.1543786 | -0.1784823 | -0.1313071 |

**4. Verdict.** **missed.** Missed. The matching link was −.00674 with interval [−.03212, .01870], below the smallest recovered link of .10 and including zero. Nearness to the other feelings had a link of −.15438.

**5. Limit.** These profiles average retrospective ratings. This result addresses one definition of a typical event. It cannot settle the separate question of whether channel readings rank intensity. The construction recovered the .10 target in 17 of 20 simulations and the .30 target in 14. Recovery did not rise consistently with the target.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP187-gradient.json](../../../docs/exchange/r42/block-105/results/TP187-gradient.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [w39_week42_r44_corners.py](../../../scripts/w39_week42_r44_corners.py) · [w39_week42_r44_gradient.py](../../../scripts/w39_week42_r44_gradient.py) · [R42-TP187-cal.md](../../../docs/exchange/r48/R42-TP187-cal.md) · [Report builder](../../../scripts/r48_reports.py)
