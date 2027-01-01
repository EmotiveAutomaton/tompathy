# R49-TP287-extract · Which recordings yielded complete quarter-second measurements on the workstation?

**1. Question and registration.** Which recordings yielded complete quarter-second measurements on the workstation? Keep partial tails separate and preserve all thirteen layers for later comparisons.

**2. Sample and exclusions.** Eight local inventories. Exclude AMI, MOSEI and EmoGator from this waveform study. 23,197 recordings including 1,652 Seamless sides and 2,800 external TESS clips.

**3. Calibration.** Verify native release, model and code hashes, every inventory digest, source count and complete interval count. Full array checks precede the stranger control.

**4. Result.** **Description.** Saved 2,382,706 complete intervals. The last four acoustic fields are unavailable and stored as zeros.

| Source | Recordings | Complete 250 ms intervals | Extraction minutes |
| --- | --- | --- | --- |
| SUBESCO | 6996 | 111542 | 111.82 |
| VIVAE | 1085 | 3379 | 5.29 |
| CREMA-D | 7404 | 71892 | 73.82 |
| RAVDESS speech | 1440 | 20612 | 19.87 |
| RAVDESS song | 1012 | 18336 | 18.12 |
| Hilton–Moser | 808 | 64464 | 60.94 |
| Seamless | 1652 | 2070861 | 1603.15 |
| TESS | 2800 | 21620 | 17.83 |

**5. Competing explanations.** More samples can reflect longer recordings. Adjacent observations share up to eight seconds of model context.

**6. Engine decision.** Verify the arrays against the indexes and check the partner join before testing spontaneous speech.

**7. Scope.** Offline preparation only. The 125 ms bins contain no real-time latency measurement. Per-recording data remain private.

[TP287-extract.json](../../../docs/exchange/r49/dec30a/results/TP287-extract.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
