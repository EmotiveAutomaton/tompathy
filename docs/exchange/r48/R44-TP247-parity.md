# R44-TP247-parity · Does direct least squares recover the registered coefficient?

**1. Question and registration.** Does direct least squares recover the registered coefficient? Reserve 4. Recompute only the point estimate.

**2. Sample and exclusions.** Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Frozen Q33 and Q80/81/93 readings. Rebuild the design from held rows and use NumPy least squares instead of cluster cross-products.

**3. Calibration.** Independent numerical audit, tolerance 1e-6.

**4. Result.** **Description.** Agreement is within the registered tolerance.

| Rows | Recomputed | Absolute gap | Tolerance |
| --- | --- | --- | --- |
| 1530 | 0.003465851 | 5.2e-17 | 1e-6 |

**5. Competing explanations.** Both implementations share the bound row definitions. No new reader scores.

**6. Engine decision.** Leave the lead unchanged.

**7. Scope.** Numerical agreement does not establish a causal interpretation.

[TP247-parity.json](../../../docs/exchange/r44/dec22a/results/TP247-parity.json) · [REGISTRATION.md](../../../docs/exchange/r44/dec22a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
