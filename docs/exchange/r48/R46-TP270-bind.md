# R46-TP270-bind · Which offline audio sources can support layer extraction?

**1. Question and registration.** Which offline audio sources can support layer extraction? Pre-score audit.

**2. Sample and exclusions.** CREMA-D, RAVDESS, Hilton-Moser, Seamless Interaction and EmoGator v1. The pinned model supplies 12 transformer layers plus the input representation.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** The model and waveform inventories are present.

| Inventory | Count |
| --- | --- |
| AudioWAV.zip | 7404 |
| Audio_Song_Actors_01-24.zip | 1012 |
| Audio_Speech_Actors_01-24.zip | 1440 |
| IDS-corpus-raw.zip | 1615 |
| Seamless audio sides | 1652 |
| EmoGator feature rows | 32090 |

**5. Competing explanations.** The Hilton-Moser archive member count includes material outside its 404 matched pairs. EmoGator features do not supply PCM.

**6. Engine decision.** Allow calibration. Require separate AMI exclusions and track checks.

**7. Scope.** Inventory counts precede audio decoding. No estimate of predictive power.

[TP270-bind.json](../../../docs/exchange/r46/dec26a/results/TP270-bind.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
