# R44-TP250-room · Can group pressure predict who will reopen a proposal?

**1. Question and registration.** Can group pressure predict who will reopen a proposal? Registered descriptive comparison. A gain of .005 nats with positive lower bound and both source signs would be needed.

**2. Sample and exclusions.** AMI (Carletta et al., 2005) and ICSI (Janin et al., 2003), CC BY 4.0. 8,371 checkpoints from 236 meetings. Only speakers who were quiet or briefly assented enter. Freeze predictors 15 seconds after each proposal. Five participant-connected folds and 2,000 meeting resamples.

**3. Calibration.** 0/100 after meeting shift and 0/100 after listener derangement. Minimum recovered dose .30 log odds.

**4. Result.** **Description.** Adding room features lost .00673 nats per decision overall. AMI and ICSI have opposite signs.

| Comparison | Estimate | 95% lower | 95% upper |
| --- | --- | --- | --- |
| all | -0.006725075 | -0.01258399 | -0.0007215613 |
| ami | 0.009149096 | 0.002202443 | 0.01650049 |
| icsi | -0.01805866 | -0.02672058 | -0.00982475 |
| Dyad over volume | -0.01542172 | -0.02107346 | -0.00947546 |
| Room over prior-floor model | 0.004519508 | 0.00224071 | 0.006545123 |

**5. Competing explanations.** A held objection must repeat an issue word. Role is proxied by earlier proposals. Speaker share and timing outperform both richer models overall. One connected ICSI fold tests cross-corpus transfer. B07 stopped before fitting when a component representative changed. B08 recovered the original folds by membership and rejected ambiguous assignments in a fixture.

**6. Engine decision.** Keep group pressure out of the mediation contract. Retain a simple speaking-history comparison.

**7. Scope.** An issue-word match may miss a paraphrase and does not establish a private veto.

[TP250-room.json](../../../docs/exchange/r44/dec22a/results/TP250-room.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
