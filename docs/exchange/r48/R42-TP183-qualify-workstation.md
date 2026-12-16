# R42-TP183-qualify-workstation · Does this host reproduce the December 15 preflight?

**1. Question and prediction.** Does this host reproduce the December 15 preflight? Check four operators, reproduce the four supplied tables and exercise the registered calls on constructed inputs.

**2. Source and size.** Class P. December 15 preflight on workstation Four operator selftests, four reference tables and example calls.

**3. Registered quantities.**

| Step | Finding | Wall minutes |
| --- | --- | --- |
| Operator selftests | 4 passed | 0.4046 |
| adds | Identical | 22.2167 |
| diff | Identical | 3.0833 |
| kinds | Identical | 7.8833 |
| labels | Identical | 2.3667 |
| Example calls | Passed | 0.3127 |
| Whole job | Exit and release verified | 36.3128 |

**4. Verdict.** **qualification passed.** All four selftests and four exact comparisons passed on workstation. The example calls also passed.

**5. Limit.** The lead script has no separate reference table. These are supplied examples. Each study still needs its own calibration. The December 12 add wrapper rejected signed inputs. This replay used the repaired bundle.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP183-qualify-workstation.json](../../../docs/exchange/r42/block-91/results/TP183-qualify-workstation.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [w39_week42_r44.py](../../../scripts/w39_week42_r44.py) · [Report builder](../../../scripts/r48_reports.py)
