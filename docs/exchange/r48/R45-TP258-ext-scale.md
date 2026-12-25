# R45-TP258-ext-scale · Does overconfidence explain the full-width network loss?

**1. Question and registration.** Does overconfidence explain the full-width network loss? If excess confidence contributes, attenuating fixed log odds should improve log likelihood with all choices unchanged.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Same held predictions as TP258-wiki-layers. Halve and quarter the network log odds without fitting a temperature. 1,714 discussion pairs. Of 4,566 distinct opening speaker keys at least 2,768 were on either outcome and 652 were shared across folds. Equal weight per layer within encoder and per encoder across seven models.

**3. Calibration.** The sign, tie, identical, informative and overconfidence checks passed. Original likelihood means agreed within 1.67e-15 across the 730 ordered archives. TP258-cal had 0/100 null calls on each contrast and 100/100 middle-dose recoveries.

**4. Result.** **Description.** The full-width network chose correctly 56.96% of the time with 83.46% mean confidence. Dividing its log odds by four recovered .4671 nats per pair without changing any choice, leaving it .0334 nats behind the full-width linear model.

| Width | Measure | Mean | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| 38 | Linear choice accuracy | 0.5966897 | 0.5815993 | 0.6115868 |
| 38 | Linear confidence | 0.5976704 | 0.5954529 | 0.5999578 |
| 38 | Linear confidence minus accuracy | 0.0009807205 | -0.01341977 | 0.01599601 |
| 38 | Linear vs plain | 0.02244774 | 0.01224282 | 0.03207063 |
| 38 | Network choice accuracy | 0.5948283 | 0.5797661 | 0.6093363 |
| 38 | Network confidence | 0.6325071 | 0.6300234 | 0.6350624 |
| 38 | Network confidence minus accuracy | 0.03767878 | 0.0235428 | 0.05230865 |
| 38 | Network vs plain | 0.01729276 | 0.004438345 | 0.02952844 |
| 38 | Half vs original network | 0.00306371 | -0.00273248 | 0.009298861 |
| 38 | Quarter vs original network | -0.006090388 | -0.01489933 | 0.003314952 |
| 38 | Half vs linear | -0.002091269 | -0.005206486 | 0.00122611 |
| 38 | Quarter vs linear | -0.01124537 | -0.01710357 | -0.00494376 |
| Full | Linear choice accuracy | 0.6024719 | 0.5859157 | 0.6173591 |
| Full | Linear confidence | 0.5782816 | 0.5764042 | 0.5802057 |
| Full | Linear confidence minus accuracy | -0.02419035 | -0.03909033 | -0.008124506 |
| Full | Linear vs plain | 0.02188807 | 0.01282045 | 0.03009705 |
| Full | Network choice accuracy | 0.5695767 | 0.5562972 | 0.5816901 |
| Full | Network confidence | 0.834641 | 0.8322856 | 0.8370555 |
| Full | Network confidence minus accuracy | 0.2650643 | 0.253208 | 0.2779401 |
| Full | Network vs plain | -0.4786751 | -0.525707 | -0.4355427 |
| Full | Half vs original network | 0.3573347 | 0.3356444 | 0.3808784 |
| Full | Quarter vs original network | 0.4671316 | 0.4347909 | 0.5025335 |
| Full | Half vs linear | -0.1432284 | -0.160638 | -0.1271745 |
| Full | Quarter vs linear | -0.03343155 | -0.03991697 | -0.02750092 |
| Full vs 38 | Network accuracy difference | -0.0252516 | -0.03595489 | -0.0145987 |

**5. Competing explanations.** Confidence and accuracy are fractions with ties scored at half credit. Likelihood differences are nats per pair. Whole-pair resampling with 2,000 paired draws yields pointwise intervals. The full-width network also made fewer correct choices than the rank-38 network, a difference of −2.53 percentage points [−3.60, −1.46].

**6. Engine decision.** Excess confidence accounts for much of the loss. Choice performance also declined. Neither rescaling is adopted. Further temperature searches on the same sample would select on the outcome.

**7. Scope.** The confidence gap is an average. It does not establish calibration at each probability or transfer to another forum.

[TP258-ext-scale.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-scale.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
