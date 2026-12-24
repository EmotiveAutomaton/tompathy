# R45-TP261-parity · Do exact path sums and best paths agree with independent enumeration?

**1. Question and registration.** Do exact path sums and best paths agree with independent enumeration? Each recursion should match exhaustive enumeration for its own target.

**2. Sample and exclusions.** Constructed seven-step, three-state chains with matching six-dimensional Student-t emissions, six degrees of freedom. 200 independent constructed fixtures. No human contributors, so no minimum contributor cell applies. Enumerate all 2,187 paths per fixture.

**3. Calibration.** Every absolute discrepancy over 1e-10 is flagged. Each 95% flag interval resamples the 200 binary fixture results with replacement 2,000 times.

**4. Result.** **Calibration.** Every marginal and best-path check agreed within 3.50e-14. Decoding by per-time marginal or by joint path differed on 34/200 fixtures, 95% rate [0.120, 0.225].

| Comparison | Max difference | Flags /200 | Flag rate 95% |
| --- | --- | --- | --- |
| log evidence | 2.842171e-14 | 0 | [0.000, 0.000] |
| posterior | 3.497203e-14 | 0 | [0.000, 0.000] |
| log best joint | 2.842171e-14 | 0 | [0.000, 0.000] |
| path identity | 0 | 0 | [0.000, 0.000] |

**5. Competing explanations.** The log of total sequence evidence exceeded the log of the most probable joint path by 0.6170 nats on average.

**6. Engine decision.** Retain the distinct estimands and keep the failed TP261 recovery gate closed.

**7. Scope.** Exact arithmetic on short chains does not validate an instrument for human emotion dynamics.

[TP261-parity.json](../../../docs/exchange/r45/dec23a/results/TP261-parity.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
