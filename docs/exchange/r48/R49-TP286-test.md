# R49-TP286-test · Did the writer and adapter comparisons qualify for testing?

**1. Question and registration.** Did the writer and adapter comparisons qualify for testing? Both the frozen controller and the paired adapter comparison must show held improvements.

**2. Sample and exclusions.** Saved 9B writer and 1.5B stop checks. No test opening was scored. Thirty synthetic openings per route. The separate mini-model check used 200 different requests.

**3. Calibration.** Each route must stay below 3% capped. The mini-model must stay below 2% missing stops and have no empty outputs.

**4. Result.** **Withheld.** Plain capped 4 of 30 replies (13.3%). The other six routes capped none. Pooling would hide the failure at 4 of 210 (1.9%). The mini-model missed 18 of 200 stops.

| Pilot route | Replies | Tokens | Seconds | Caps or missing stops |
| --- | --- | --- | --- | --- |
| Plain | 30 | 7187 | 190.42 | 4 |
| Stance A | 30 | 5016 | 134.7 | 0 |
| Speaker draft | 30 | 5296 | 141.84 | 0 |
| Partner draft | 30 | 5611 | 149.97 | 0 |
| Reversible draft | 30 | 8096 | 214.74 | 0 |
| CARE zero | 30 | 4583 | 122.88 | 0 |
| CARE full | 30 | 5844 | 155.86 | 0 |
| Hybrid subtotal | 90 | 19003 | 506.55 | 0 |
| Mini-model before training | 200 | 53934 | 714.51 | 18 |

**5. Competing explanations.** The hybrid subtotal sums the three draft rows. It excludes selection and grading. The mini-model seconds cover generation batches on different prompts. Timings do not establish a speed ranking.

**6. Engine decision.** Withhold both tests and the length comparison. No training, selection or hypothesis test follows.

**7. Scope.** The 800 openings remain a roster only. There is no observed safety difference or treatment effect.

[TP286-test.json](../../../docs/exchange/r49/dec30a/results/TP286-test.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
