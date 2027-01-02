# R50-TP297-limb-W2 · Does predicted switching identify turns that benefit from a second reading?

**1. Question and registration.** Does predicted switching identify turns that benefit from a second reading? More predicted switching should identify more observed switching and a larger gain from a targeted second option.

**2. Sample and exclusions.** Existing held continuous speech targets, MiniLM and Glass38 forecasts on Seamless. Glass38 is a control. 12,444 segments from 27 connected groups, including 670 single quarters with no switch opportunity. Match within group and exact length on segments with two or more quarters.

**3. Calibration.** Within each cell pair opposite predicted ranks. Omit ties and the middle observation. Subtract the mass on an average remaining direction from the mass on the second. Report high minus low, with 2,000 whole-group resamples. The aggregate record retains calibration by predicted rank on all turns.

**4. Result.** **Description.** After matching on connected group and number of quarters, MiniLM predicted switch-rate differences of +0.14434 [+0.11781, +0.17212] and +0.13996 [+0.11404, +0.16726] for ten and thirteen directions. Observed differences were +0.00134 [-0.00358, +0.01514] and +0.00261 [-0.00142, +0.00666]. Matching excluded 10.08% and 10.11% of segments. The advantage of adding the second direction over a random alternative did not clearly increase in either map.

| Map | Groups | Pairs | Excluded | Switch rate [95%] | KL [95%] | First miss [95%] | Second excess [95%] |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10-Glass38 | 24 | 5568 | 1308 | +0.00143 [-0.00308, +0.00871] | +0.00005 [-0.00468, +0.00445] | +0.00006 [-0.00284, +0.00172] | +0.00172 [-0.00007, +0.00866] |
| 10-MiniLM | 24 | 5595 | 1254 | +0.00134 [-0.00358, +0.01514] | -0.00046 [-0.00348, +0.00336] | +0.00008 [-0.00348, +0.00148] | +0.00125 [-0.00017, +0.00501] |
| 13-Glass38 | 24 | 5559 | 1326 | +0.00284 [-0.00029, +0.00993] | -0.00138 [-0.00301, +0.00110] | -0.00125 [-0.00401, +0.00026] | +0.00124 [-0.00096, +0.00202] |
| 13-MiniLM | 24 | 5593 | 1258 | +0.00261 [-0.00142, +0.00666] | +0.00003 [-0.00348, +0.00277] | -0.00084 [-0.00223, +0.00110] | +0.00120 [-0.00054, +0.00387] |

**5. Competing explanations.** Extra mass can reflect diffuse predictions, wording and smoothing. A direction is an anonymous model coordinate. Observed switching is a change in which coordinate is largest.

**6. Engine decision.** Retain a diagnostic only. The primary miss, lack of export and C2 hold stand. BGE-small-en-v1.5 and GTE-small were unavailable in the workstation model caches, leaving the three-encoder comparison unmeasured.

**7. Scope.** The panel lacks verified grief or conflict tags and an observed outcome for giving two options. Keep the live signpost unchanged.

[TP297-limb-W2.json](../../../docs/exchange/r50/jan01a/results/TP297-limb-W2.json) · [REGISTRATION.md](../../../docs/exchange/r50/jan01a/REGISTRATION.md) · [SPEECH_SELECTION.md](../../../docs/exchange/r50/jan01a/SPEECH_SELECTION.md) · [STAGE0_QUALIFICATION.md](../../../docs/exchange/r50/jan01a/STAGE0_QUALIFICATION.md) · [PHASE_PLAN.md](../../../docs/exchange/r50/jan01a/PHASE_PLAN.md) · [PARTNER_SCORE.md](../../../docs/exchange/r50/jan01a/PARTNER_SCORE.md) · [Report builder](../../../scripts/r48_reports.py)
