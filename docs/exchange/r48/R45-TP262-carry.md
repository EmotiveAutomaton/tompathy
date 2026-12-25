# R45-TP262-carry · Does participation during laughter predict speaking share five to twenty minutes later?

**1. Question and registration.** Does participation during laughter predict speaking share five to twenty minutes later? The participation measure should improve prediction beyond its baseline.

**2. Sample and exclusions.** AMI (Carletta et al., 2005) and ICSI (Janin et al., 2003). Time-aligned meeting annotations matched to the frozen speech projection. On AMI, both shared-bout comparisons cover 156 speakers in 31 components. The single versus shared comparison covers 178 speakers in 33 components. All reported arms clear the eleven-contributor floor. Proposal uptake lacked independent support.

**3. Calibration.** Pooled simulated controls recovered 1,000/1,000 plants with 27/1,000 false calls. Five component folds, 2,000 paired whole-component draws. Verified source and saved windows. No independent fit replay.

**4. Result.** **Description.** Every held gain was negative and each interval crossed zero. Shared-bout speaking share had a positive partial slope, but held prediction fell by .002062 nats.

| Target | Bouts | Speaker observations | Meetings | Components | Gain in nats [95%] | Partial slope [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| Word share | 295 | 670 | 87 | 31 | -0.002062 [-0.014941, +0.007995] | +0.090618 [+0.001312, +0.184164] |
| Verbal alignment | 295 | 670 | 87 | 31 | -0.002384 [-0.005795, +0.000377] | +0.000643 [-0.072659, +0.076818] |
| Single vs shared, word share | 971 | 1346 | 113 | 33 | -0.000166 [-0.000812, +0.000536] | +0.018004 [-0.033098, +0.076176] |

**5. Competing explanations.** Adjust for earlier speaking behavior, word counts and elapsed time. The single-laugh comparison also adjusts for exposure share. Keep recurring speakers in one fold.

**6. Engine decision.** No contrast clears .005 nats with a positive lower bound. Retain the same-speaker earlier-window check.

**7. Scope.** Speech away from laughter is only a proxy for return to work. These data do not identify changes in status or intent.

[TP262-carry.json](../../../docs/exchange/r45/dec23a/results/TP262-carry.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
