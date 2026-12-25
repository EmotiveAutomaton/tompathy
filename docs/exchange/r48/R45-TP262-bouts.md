# R45-TP262-bouts · Which meetings support delayed comparisons after laughter?

**1. Question and registration.** Which meetings support delayed comparisons after laughter? Merge overlapping events and gaps up to two seconds. Require 11 people and 11 components for a comparison.

**2. Sample and exclusions.** AMI (Carletta et al., 2005) and ICSI (Janin et al., 2003). Time-aligned meeting annotations matched to the frozen speech projection. AMI has 34 connected components. ICSI forms one connected component and fails the speaker support check. Suppress its event counts.

**3. Calibration.** Event timing and attribution fixtures passed. Artifact and source pins match. This coverage inventory has no estimated effect or interval.

**4. Result.** **Description.** AMI supplies 6,221 distinct bouts after deduplication and grouping. Its 189 linked speakers exceed the eleven-person minimum.

| Corpus | Meetings with events | Speakers | Events | Bouts | Components |
| --- | --- | --- | --- | --- | --- |
| AMI | 171 | 189 | 9686 | 6221 | 34 |

**5. Competing explanations.** The earlier speech-only projection omits vocal events with no words. Read the dedicated event attributes and require a unique speaker on each channel.

**6. Engine decision.** Evaluate AMI separately. Hold ICSI out of the predictive comparison.

**7. Scope.** Two people laughing nearby does not establish agreement or the intention of either speaker.

[TP262-bouts.json](../../../docs/exchange/r45/dec23a/results/TP262-bouts.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
