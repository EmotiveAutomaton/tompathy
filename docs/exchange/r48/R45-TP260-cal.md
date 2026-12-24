# R45-TP260-cal · Do future inputs alter a frame, and how often do both shams lose by chance?

**1. Question and registration.** Do future inputs alter a frame, and how often do both shams lose by chance? A prefix-only implementation should reproduce earlier frames.

**2. Sample and exclusions.** Synthetic 16 kHz streams and independent white-noise arrays. 100 sessions, 2,000 frames. Separately 200 null panels of 32 sessions with 20 steps and 14 coordinates.

**3. Calibration.** Zero changes before the replaced suffix. At most 10 joint null wins in 200. Yoked lower bound from 2,000 session draws and 95th percentile of 200 rotations.

**4. Result.** **Calibration.** All encoded frames replayed exactly. Two of 200 panels beat both controls. The rotation test on its own exceeded ten calls.

| Check | Count |
| --- | --- |
| Changed earlier frames | 0 |
| Yoked only test | 7 |
| Orthogonal rotation test | 12 |
| Signed permutation test | 10 |
| Both required comparisons | 2 |

**5. Competing explanations.** A common rotation preserves vector norms, while signed permutations retain the individual time series up to sign and order. Yoking used the next synthetic stranger.

**6. Engine decision.** Proceed with the engineering demonstration only. Warm frame creation and serialization p50, p95 and p99 were 0.486, 0.602, 0.733 ms over 3,960 timed frames.

**7. Scope.** This excludes model inference, network and rendering, and tests no human state.

[TP260-cal.json](../../../docs/exchange/r45/dec23a/results/TP260-cal.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
