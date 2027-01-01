# R49-TP287-ext-formants · Does removing formants change predictions more in clips with greater formant movement?

**1. Question and registration.** Does removing formants change predictions more in clips with greater formant movement? Compare upper-only minus full removal in two movement strata on jointly held actors and scripts.

**2. Sample and exclusions.** Saved CREMA-D and SUBESCO forecasts with the training fold's median threshold. See [the protocol](../r49/dec30a/SCRUB.md). Count unavailable movement separately. Keep all other clips within their original actor groups.

**3. Calibration.** Both forecast hashes verified independently of the external TESS predictions. Use 2,000 paired actor draws.

**4. Result.** **Description.** Positive gains favor retaining formants. Each reported interval describes its own stratum.

| Source | Motion | Clips | Actors | Accuracy gain [95%] | Log gain [95%] |
| --- | --- | --- | --- | --- | --- |
| CREMA-D | At or below | 3714 | 91 | +0.0664 [+0.0493, +0.0838] | +0.1268 [+0.1106, +0.1428] |
| CREMA-D | Above | 3690 | 91 | +0.0476 [+0.0331, +0.0622] | +0.1031 [+0.0744, +0.1294] |
| CREMA-D | Missing movement | 0 | — | — | — |
| SUBESCO | At or below | 3517 | 20 | +0.0363 [+0.0173, +0.0583] | +0.0864 [+0.0544, +0.1191] |
| SUBESCO | Above | 3479 | 20 | +0.0282 [+0.0148, +0.0409] | +0.0469 [+0.0047, +0.0827] |
| SUBESCO | Missing movement | 0 | — | — | — |

**5. Competing explanations.** Motion also varies with utterance duration and phonetic content. Separate intervals do not test the interaction.

**6. Engine decision.** Retain the contrast as descriptive. Preserve the original word-removal comparison.

**7. Scope.** No refitting or causal effect of vowel tension. The comparison carries no primary verdict.

[TP287-ext-formants.json](../../../docs/exchange/r49/dec30a/results/TP287-ext-formants.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
