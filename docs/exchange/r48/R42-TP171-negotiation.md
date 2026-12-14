# R42-TP171-negotiation · Does using the second reader change the whole-text comparison?

**1. Question and prediction.** Does using the second reader change the whole-text comparison? Compare fixed forecasts with length and signed pleasantness from B alone or the paired mean of W and B. Use the source margins and the original length replay. Report 2,000 paired resamples and 200 shuffles.

**2. Source and size.** Class P. CaSiNo, ordinary dialogue turns only. 11,919 texts. W scored 11,919 and B scored 11,919. The primary forecast uses 11,919 texts from 2,060 dialogue roles. Agreement on 11,919 paired texts was 0.71762. Across 2,060 means it was 0.80685.

**3. Registered quantities.**

| Reader | Outcome | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Corrected margin | Registered word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | Partner's liking, Partner's satisfaction | -0.1022616 | -0.1454182 | -0.05838729 | -0.1337616 | -0.1796938 | -0.08737488 | 0.0114281 | 0.00145748 | 0.02176517 | 0.095188 | gone |
| mean | Partner's liking, Partner's satisfaction | -0.108466 | -0.1511567 | -0.06436347 | -0.1250866 | -0.1680399 | -0.07955606 | 0.01068383 | 0.002149331 | 0.01959714 | 0.095188 | gone |

**4. Verdict.** **second-reader check.** Primary corrected leads were B -0.13376 (95% interval -0.17969 to -0.08737) (gone), mean -0.12509 (95% interval -0.16804 to -0.07956) (gone).

**5. Limit.** Both readers can share errors. Paired means require both ratings on a text. Unobserved controls receive the training-fold mean. The original calibration and length comparisons stand. This check covers whole texts only. Dialogue roles may include returning participants. TP160-negotiation used W on the same primary forecast.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP171-negotiation.json](../../../docs/exchange/r42/block-42/results/TP171-negotiation.json) · [w39_week42_second.py](../../../scripts/w39_week42_second.py) · [R42-TP160-negotiation.md](../../../docs/exchange/r48/R42-TP160-negotiation.md) · [Report builder](../../../scripts/r48_reports.py)
