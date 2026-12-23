# R44-TP246-parity · Does direct least squares recover the registered coefficient?

**1. Question and registration.** Does direct least squares recover the registered coefficient? Reserve 4. Recompute only the point estimate.

**2. Sample and exclusions.** AMI (Carletta et al., 2005) and ICSI (Janin et al., 2003), CC BY 4.0. Rebuild the design from held rows and use NumPy least squares instead of cluster cross-products.

**3. Calibration.** Independent numerical audit, tolerance 1e-6.

**4. Result.** **Description.** Agreement is within the registered tolerance.

| Rows | Recomputed | Absolute gap | Tolerance |
| --- | --- | --- | --- |
| 39642 | -0.03616173 | 3.82e-15 | 1e-6 |

**5. Competing explanations.** Both implementations share the bound row definitions. No new reader scores.

**6. Engine decision.** Leave the lead unchanged.

**7. Scope.** Numerical agreement does not establish a causal interpretation.

[TP246-parity.json](../../../docs/exchange/r44/dec22a/results/TP246-parity.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
