# R42-TP210-made · Can this drop distinguish changes in subjects from changes in the link itself?

**1. Question and prediction.** Can this drop distinguish changes in subjects from changes in the link itself? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. Blog Authorship Corpus, Schler et al. (2006). TP193-drift anchors the counts and observed gap. 852 writers and 138,829 openings or their matched simulated counts. 4.462 seconds.

**3. Registered quantities.**

| World | Median gap | 2.5% | 97.5% |
| --- | --- | --- | --- |
| fixed | 0.003269419 | -0.04945314 | 0.0612794 |
| subject drift | -0.3538378 | -0.4071628 | -0.2917299 |
| subject change | -0.7808835 | -0.8217103 | -0.7305715 |
| coupling .10 | -0.1049256 | -0.1580468 | -0.03582018 |
| coupling .20 | -0.3440675 | -0.3981701 | -0.273051 |
| coupling .30 | -0.5958787 | -0.6457107 | -0.5354368 |

**4. Verdict.** **description.** The drop grew with planted coupling drift. Subject drift also gave a drop comparable to the .20 coupling case. The real median lies inside the fixed and .10 bands only.

**5. Limit.** The signed gap is early versus late repeatability less alternating repeatability. Reader pleasantness can vary with topics. This comparison cannot isolate a change in a writer’s own feelings. 100 simulated panels with observed counts. For each writer draw a link with SD .12 and a random drift sign. Add a common topic to the score and pleasantness with loadings .30 and .50. Move the score loading by up to .45 gradually or in a step, or vary the direct link by the stated amount. Each draw uses one generic score, so the bands are descriptive references for the real median across 19 correlated tags.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP210-made.json](../../../docs/exchange/r42/block-123/results/TP210-made.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [drift45A-plan.json](../../../docs/exchange/r42/block-123/drift45A-plan.json) · [w39_week42_cpu16.py](../../../scripts/w39_week42_cpu16.py) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [w39_week42_r45_drift.py](../../../scripts/w39_week42_r45_drift.py) · [R42-TP193-drift.md](../../../docs/exchange/r48/R42-TP193-drift.md) · [Report builder](../../../scripts/r48_reports.py)
