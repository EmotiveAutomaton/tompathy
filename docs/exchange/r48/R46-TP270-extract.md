# R46-TP270-extract · Which recordings passed the offline feature checks?

**1. Question and registration.** Which recordings passed the offline feature checks? Every named member should yield a verifiable private artifact.

**2. Sample and exclusions.** CREMA-D, RAVDESS, Hilton-Moser vocalizations and Seamless sides. Only the bound WAV members entered. 12,316 recordings across four collections. Speech and song are separate parts of RAVDESS.

**3. Calibration.** Each output needs 13 states, three summaries and width 768, plus finite 26-column acoustic frames. No inferential interval applies.

**4. Result.** **Description.** All 12,316 recordings yielded finite summaries of 13 hidden states.

| Collection | Recordings |
| --- | --- |
| CREMA-D | 7404 |
| RAVDESS speech | 1440 |
| RAVDESS song | 1012 |
| Hilton-Moser | 808 |
| Seamless | 1652 |

**5. Competing explanations.** Inventory counts, model digest and the ordered artifact hash must match. Each member uses its own source key.

**6. Engine decision.** Retain the summaries only for the independent offline check of geometry. Keep the failed voice decision.

**7. Scope.** The summaries include later frames. They cannot establish causal latency, channel meaning or speaker specificity. AMI remains separate.

[TP270-extract.json](../../../docs/exchange/r46/dec26a/results/TP270-extract.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
