# R45-TP258-bind · Which local encoders expose hidden states?

**1. Question and registration.** Which local encoders expose hidden states? Pre-score audit.

**2. Sample and exclusions.** Four pinned safetensors models loaded offline on W. ConvoKit, CoAuthor and prior opened CaSiNo source indices. Three forward checks per model on a constructed sentence. 4,188 Wikipedia conversations, 16,855 menu rows for 61 writers and 396 previously opened dialogues.

**3. Calibration.** Binding only. No fitted effect, interval or hypothesis test.

**4. Result.** **Description.** All four exposed finite states of the expected shape. The CMV Awry directory was absent.

| Encoder | Layers | Width | Median seconds |
| --- | --- | --- | --- |
| base | 12 | 768 | 0.047847 |
| minilm | 6 | 384 | 0.007812 |
| qwen | 24 | 896 | 0.184966 |
| smol | 32 | 960 | 0.156045 |

**5. Competing explanations.** The first W02 launch stopped before model loading because Windows stripped the empty device setting. W03 explicitly hid CUDA and checked its absence. No previous input check was repeated.

**6. Engine decision.** Check whether pair keys are pointers before interpreting the zero repeated-key count.

**7. Scope.** A working encoder does not supply the 38 theory scores or a second benchmark domain.

[TP258-bind.json](../../../docs/exchange/r45/dec23a/results/TP258-bind.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
