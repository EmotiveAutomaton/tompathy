# R50-TP293-bind · Are the speech pair groups disjoint?

**1. Question and registration.** Are the speech pair groups disjoint? A speaker component belongs to only one outer fold.

**2. Sample and exclusions.** Seamless matching index and signed forecast clock. 12,444 eligible segments across 27 connected components.

**3. Calibration.** Verify the parent file and clock pins. Read only the group and fold arrays.

**4. Result.** **Description.** All components keep a single fold. Fold sizes are uneven.

| Fold | Segments |
| --- | --- |
| 1 | 649 |
| 2 | 5336 |
| 3 | 5576 |
| 4 | 481 |
| 5 | 402 |

**5. Competing explanations.** Two folds contain most segments. Resample components and report fold sensitivity.

**6. Engine decision.** Separate the timing forecast roster before outcome scoring.

**7. Scope.** The 12,444 segments cannot stand in for the 4,982 timing examples.

[TP293-bind.json](../../../docs/exchange/r50/jan01a/results/TP293-bind.json) · [STAGE0.md](../../../docs/exchange/r50/jan01a/STAGE0.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
