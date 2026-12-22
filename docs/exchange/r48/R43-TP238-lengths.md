# R43-TP238-lengths · Which sequence lengths contributed to the simulated switching decisions?

**1. Question and prediction.** Which sequence lengths contributed to the simulated switching decisions? Reconstruct the mix of lengths without fitting any model again.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. The original TP238 calibration supplied length and gap distributions. Only the random roster and split indices were reconstructed. 220 simulated sets of 500 writers, 250 held out per set. The excluded pilot stays excluded.

**3. Registered quantities.**

| World | Stay | Gap in SD | Sets | Positive sets | 40–79 | 80–119 | 120–159 | 160–199 | 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Single regime | 0 | 0 | 50 | 0 | 6907 | 2457 | 1294 | 630 | 1212 |
| Smooth drift | 0 | 0 | 50 | 50 | 6939 | 2340 | 1312 | 642 | 1267 |
| Two states | 0.9 | 0.5 | 10 | 0 | 1384 | 521 | 240 | 126 | 229 |
| Two states | 0.9 | 1 | 10 | 10 | 1363 | 491 | 250 | 120 | 276 |
| Two states | 0.9 | 1.5 | 10 | 10 | 1379 | 478 | 264 | 113 | 266 |
| Two states | 0.97 | 0.5 | 10 | 9 | 1386 | 483 | 247 | 119 | 265 |
| Two states | 0.97 | 1 | 10 | 10 | 1388 | 499 | 261 | 121 | 231 |
| Two states | 0.97 | 1.5 | 10 | 10 | 1359 | 513 | 262 | 143 | 223 |
| Three states | 0.9 | 0.5 | 10 | 0 | 1365 | 492 | 238 | 123 | 282 |
| Three states | 0.9 | 1 | 10 | 10 | 1397 | 482 | 249 | 139 | 233 |
| Three states | 0.9 | 1.5 | 10 | 10 | 1365 | 499 | 245 | 127 | 264 |
| Three states | 0.97 | 0.5 | 10 | 2 | 1409 | 485 | 277 | 114 | 215 |
| Three states | 0.97 | 1 | 10 | 10 | 1353 | 487 | 254 | 129 | 277 |
| Three states | 0.97 | 1.5 | 10 | 10 | 1406 | 479 | 256 | 118 | 241 |

**4. Verdict.** **Description.** All 55,000 held sequences and the counts from positive sets reconcile to the original decisions. The linked JSON records each length from 40 through 200 separately in ascending order.

**5. Limit.** The decision belongs to a whole set, which can contain many lengths. These totals cannot measure detection power at a single length. The original check mistook all 50 smooth-drift controls for discrete switches. The real-data fits remain closed.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP238-lengths.json](../../../docs/exchange/r43/dec21a/results/TP238-lengths.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
