# R50-TP297-limb-W1 · How long does the strongest speech direction persist?

**1. Question and registration.** How long does the strongest speech direction persist? Local continuity can make a direction persist even when speech varies smoothly.

**2. Sample and exclusions.** TP287 temporal features and fixed TP292 maps. Keep song separate. TESS uses the first frozen CREMA-D map, with words as groups. 2,382,706 quarters across 55 held charts and one external transfer. Zero new extractions. Paired RMS uses 200 SUBESCO actor-sentence cells and 96 RAVDESS speech cells per contrast.

**3. Calibration.** Values are excess repetition above random ordering within the same recording and eight-second section. The first four columns of estimates compare adjacent windows. The last gives the one-second result with a 95% whole-group interval from 2,000 draws. Only two pairs were available at one second in VIVAE. The aggregate record includes all common-lag estimates and acoustic profiles by type.

**4. Result.** **Description.** On Seamless with ten directions, excess agreement on adjacent windows was +0.1387 at 125 ms and +0.0567 at 1,000 ms. With the lag held at one second, it was +0.0064 [+0.0012, +0.0091] and +0.0567 [+0.0543, +0.0591] on 452,363 pairs. V4_128 predicted lower volume. DISGUST minus neutral RMS was +5.35 dB [+4.12, +6.62] on SUBESCO and +2.14 dB [+0.46, +3.86] on RAVDESS, both in the opposite direction. For V4_172, HAPPY minus CALM was +7.70 dB [+6.62, +8.94] with 37.5% overlap in 2 dB bins.

| Panel | Directions | Groups | 125 ms | 250 ms | 500 ms | 1 s | 1 s [95%] |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SUBESCO | 10 | 20 | +0.1859 | +0.1313 | +0.0666 | -0.0021 | -0.0021 [-0.0085, +0.0053] |
| SUBESCO | 13 | 20 | +0.1865 | +0.1312 | +0.0670 | -0.0001 | -0.0001 [-0.0064, +0.0073] |
| VIVAE | 10 | 11 | +0.0810 | +0.0346 | +0.0044 | +0.0000 | +0.0000 (interval unavailable) |
| VIVAE | 13 | 11 | +0.0820 | +0.0251 | +0.0037 | +0.0000 | +0.0000 (interval unavailable) |
| CREMA-D | 10 | 91 | +0.0562 | +0.0297 | +0.0110 | -0.0004 | -0.0004 [-0.0018, +0.0009] |
| CREMA-D | 13 | 91 | +0.0556 | +0.0310 | +0.0093 | -0.0003 | -0.0003 [-0.0013, +0.0005] |
| RAVDESS speech | 10 | 24 | +0.1275 | +0.0849 | +0.0428 | +0.0030 | +0.0030 [-0.0010, +0.0070] |
| RAVDESS speech | 13 | 24 | +0.1269 | +0.0792 | +0.0337 | +0.0052 | +0.0052 [+0.0024, +0.0080] |
| RAVDESS song | 10 | 23 | +0.1480 | +0.0985 | +0.0431 | +0.0155 | +0.0155 [+0.0079, +0.0228] |
| RAVDESS song | 13 | 23 | +0.1403 | +0.0946 | +0.0352 | +0.0086 | +0.0086 [+0.0024, +0.0149] |
| Adult and infant-directed | 10 | 404 | +0.1048 | +0.0690 | +0.0380 | +0.0240 | +0.0240 [+0.0195, +0.0284] |
| Adult and infant-directed | 13 | 404 | +0.0993 | +0.0643 | +0.0347 | +0.0247 | +0.0247 [+0.0206, +0.0286] |
| Seamless | 10 | 32 | +0.1387 | +0.1120 | +0.0860 | +0.0567 | +0.0567 [+0.0543, +0.0591] |
| Seamless | 13 | 32 | +0.1409 | +0.1139 | +0.0874 | +0.0572 | +0.0572 [+0.0495, +0.0588] |
| TESS external | 10 | 200 | +0.0494 | -0.0158 | +0.0068 | +0.0000 | +0.0000 [+0.0000, +0.0000] |
| TESS external | 13 | 200 | +0.0520 | -0.0124 | +0.0035 | +0.0000 | +0.0000 [+0.0000, +0.0000] |

**5. Competing explanations.** Encoder context, smoothing, speech contents and repeated actors can produce persistence. Low and high bands approximate spectral tilt. Speech rate is available only inside matched turns. Studio loudness is sensitive to recording practices.

**6. Engine decision.** Across all charts, 7 of 2,520 possible pairs at ten directions and 18 of 4,368 at thirteen were never jointly active. Empty cells cannot identify inhibition. Keep directions anonymous. The earlier result against discreteness stands.

**7. Scope.** No independent VIVAE disgust, gag or retch label was present. The cross-context comparison is unavailable. The HAPPY and CALM measurements describe acted loudness. They cannot establish private states or justify a live decision.

[TP297-limb-W1.json](../../../docs/exchange/r50/jan01a/results/TP297-limb-W1.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [MULTISCALE_PLAN.md](../../../docs/exchange/r50/jan01a/MULTISCALE_PLAN.md) · [SPEECH_MARGINS.md](../../../docs/exchange/r50/jan01a/SPEECH_MARGINS.md) · [Report builder](../../../scripts/r48_reports.py)
