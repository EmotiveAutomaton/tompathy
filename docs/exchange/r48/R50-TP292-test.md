# R50-TP292-test · Does held speech clear both smooth references on all three statistics?

**1. Question and registration.** Does held speech clear both smooth references on all three statistics? All six margins must be positive in both banks, with positive lower limits and a five-position Holm decision.

**2. Sample and exclusions.** Seven workstation panels, including RAVDESS song separately. Train-only maps, held speakers and eligible held scripts. The synthetic clouds match training covariance. 2,361,086 quarters across 55 splits. Studio speech contributed 271,889, conversation 2,070,861 and song 18,336. Reserve 21,620 TESS quarters for transfer.

**3. Calibration.** Known directions recovered 200/200 at each count. Blinded discovery recovered 190/200 and 185/200 with zero smooth false calls. Use the largest of 39 references and 2,000 whole-group draws.

**4. Result.** **Against.** The selected 18 directions cleared only the pairwise cavity test. Concentration and exclusion missed against both rivals in both banks. Maximum one-sided p = 1. The thirteen-direction model scored 0.429895 nats per quarter above ten in studio speech and 0.583404 above ten in conversation. The full likelihood and sensitivity tables preserve all counts.

| Bank | Fit | Cloud | Metric | Margin | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- |
| Studio | 18 selected | Full | Concentration | -0.009099 | -0.014423 | -0.006010 |
| Studio | 18 selected | Full | Cavity | +0.051847 | +0.045408 | +0.069868 |
| Studio | 18 selected | Full | Exclusion | -0.031726 | -0.036160 | -0.030064 |
| Studio | 18 selected | Four | Concentration | -0.011956 | -0.017075 | -0.008776 |
| Studio | 18 selected | Four | Cavity | +0.074640 | +0.066443 | +0.090805 |
| Studio | 18 selected | Four | Exclusion | -0.032956 | -0.037476 | -0.031391 |
| Seamless | 18 selected | Full | Concentration | -0.007356 | -0.008196 | -0.006606 |
| Seamless | 18 selected | Full | Cavity | +0.145500 | +0.142911 | +0.149699 |
| Seamless | 18 selected | Full | Exclusion | -0.046067 | -0.046646 | -0.045511 |
| Seamless | 18 selected | Four | Concentration | -0.011897 | -0.012709 | -0.011193 |
| Seamless | 18 selected | Four | Cavity | +0.164227 | +0.162038 | +0.168071 |
| Seamless | 18 selected | Four | Exclusion | -0.048145 | -0.048701 | -0.047613 |

**5. Competing explanations.** More directions can cover a continuous distribution better. One connected group provided 73.1% of conversation quarters. Its omission left the joint miss intact. The ten-direction exclusion intervals widened across zero under the 32-group sensitivity.

**6. Engine decision.** Retain the negative result in the five-position family. Continue TP293 with anonymous continuous trajectories. Do not enable discrete channel labels or a live model.

**7. Scope.** The fitted trajectories are offline summaries of voice. They cannot identify private feelings or a neural mechanism. The formal family adjustment is pending.

[TP292-test.json](../../../docs/exchange/r50/jan01a/results/TP292-test.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [SPEECH_CLUSTER_CHECK.md](../../../docs/exchange/r50/jan01a/SPEECH_CLUSTER_CHECK.md) · [SPEECH_MARGINS.md](../../../docs/exchange/r50/jan01a/SPEECH_MARGINS.md) · [Report builder](../../../scripts/r48_reports.py)
