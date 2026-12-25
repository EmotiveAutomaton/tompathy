# R45-TP258-ext-speakers · Do the Wikipedia gains persist without recurring opening speakers?

**1. Question and registration.** Do the Wikipedia gains persist without recurring opening speakers? Check the direction of both linear gains after excluding every pair with an opening key elsewhere.

**2. Sample and exclusions.** Conversations Gone Awry, Wikipedia (Zhang et al., 2018). Saved predictions from TP258-wiki-layers. No refit. A key must appear in no other pair, including within the same fold. 445 isolated pairs with 1,509 opening speaker keys. The remaining 1,269 pairs contain 3,057 keys. Both subsets clear 11 pairs and 11 distinct contributors per outcome.

**3. Calibration.** The repeated-key fixture, sign reversal and equal-score null passed. Ten constructed fold files reproduced within 7e-17 and two altered controls were rejected. Parent calibration had 0/100 null calls on either contrast and 100/100 medium recoveries. Original layer averages matched within 2.23e-16.

**4. Result.** **Description.** With isolated opening speakers, the linear model gained .034968 nats per pair at rank 38 and .033941 at full width over plain cues. The rank-38 network gained .030581. Its difference against linear included zero. The full-width network lost .402308 against plain cues.

| Width | Log likelihood contrast | All 1,714 | Isolated 445 | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 38 | linear minus plain | 0.02244774 | 0.03496821 | 0.01549343 | 0.05315347 |
| 38 | nonlinear minus plain | 0.01729276 | 0.03058058 | 0.005689573 | 0.05418593 |
| 38 | nonlinear minus linear | -0.005154979 | -0.004387633 | -0.01131699 | 0.001907368 |
| full | linear minus plain | 0.02188807 | 0.03394131 | 0.01797581 | 0.04958447 |
| full | nonlinear minus plain | -0.4786751 | -0.4023077 | -0.4852642 | -0.3228684 |
| full | nonlinear minus linear | -0.5005631 | -0.436249 | -0.5068264 | -0.3675791 |

**5. Competing explanations.** Average held log likelihood differences over layers within each encoder, then weight each encoder equally. The full sample is a reference. Only the isolated sample receives 2,000 paired resamples and pointwise intervals.

**6. Engine decision.** Recurring opening keys cannot fully explain the gains on these pairs. No test of the difference between subsets was made.

**7. Scope.** Isolation selects a different mix of discussions. A key need not identify a unique person, and speakers outside the openings can recur.

[TP258-ext-speakers.json](../../../docs/exchange/r45/dec23a/results/TP258-ext-speakers.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
