# R42-TP167-selftests · Do the three supplied operators pass their constructed selftests on both hosts?

**1. Question and prediction.** Do the three supplied operators pass their constructed selftests on both hosts? A failing selftest holds only the studies that require its operator.

**2. Source and size.** Class P. The supplied Round 42 operator files and replay driver, unpacked independently on both hosts. Three operators on each of two machines. No human observations.

**3. Registered quantities.**

| Operator | Host | Selftest | Operator SHA-256 |
| --- | --- | --- | --- |
| blocks | Spark | passed | 6f4fe77cb7a8b20e89843fe3592d62a218b66319d10f45fac068bb7b25103f61 |
| lead | Spark | passed | d574c4abd120179586408e9fdc08faad92ee2beba0f38c707eb1079537bce538 |
| rater | Spark | passed | 19c4f27259ce2c203fbf924f4e10a86fd2b9abbcce891dd8d48d254b25fab822 |
| blocks | Workstation | passed | 6f4fe77cb7a8b20e89843fe3592d62a218b66319d10f45fac068bb7b25103f61 |
| lead | Workstation | passed | d574c4abd120179586408e9fdc08faad92ee2beba0f38c707eb1079537bce538 |
| rater | Workstation | passed | 19c4f27259ce2c203fbf924f4e10a86fd2b9abbcce891dd8d48d254b25fab822 |

**4. Verdict.** **descriptive.** All six checks passed. The full replay is a separate run.

**5. Limit.** Selftests check the implementation on constructed inputs. They provide no evidence about a human study outcome. The supplied Round 42 preflight tables are the reference for the separate full replay.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP167-selftests.json](../../../docs/exchange/r42/block-01/results/TP167-selftests.json) · [w39_week42.py](../../../scripts/w39_week42.py) · [Report builder](../../../scripts/r48_reports.py)
