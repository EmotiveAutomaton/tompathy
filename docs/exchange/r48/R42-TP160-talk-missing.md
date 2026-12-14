# R42-TP160-talk-missing · Does the predictive lead survive five treatments of missing Wikipedia ratings?

**1. Question and prediction.** Does the predictive lead survive five treatments of missing Wikipedia ratings? Use the full fixed topic-and-tag forecast and refit the plain comparison in the original five speaker folds. Omit wholly unscored speakers, include their missing fraction as a predictor, or impute every missing message at −4, 0 or +4. Apply each rule without using the outcome. Report 2,000 paired speaker draws and 200 shuffles.

**2. Source and size.** Class P. Exploratory follow-up to TP160-talk-coverage on the ConvoKit Wiki corpus, CC BY-SA 4.0. 2,948 speakers and 190,368 messages. Three speakers have no usable ratings. The complete-speaker arm excludes these three. All other arms use the full roster.

**3. Registered quantities.**

| Scenario | Speakers | Topics and tags | Plain skill | Ordinary lead | Lower 95% | Upper 95% | Shuffle passes / 200 | Zero-margin lead |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coverage-feature | 2948 | 0.1851561 | 0.01345026 | 0.1717059 | 0.1215895 | 0.2119052 | 0 | met |
| high | 2948 | 0.1851561 | 0.01020438 | 0.1749517 | 0.126651 | 0.2135363 | 0 | met |
| low | 2948 | 0.1851561 | 0.006481531 | 0.1786746 | 0.1301904 | 0.2143609 | 0 | met |
| neutral | 2948 | 0.1851561 | 0.007490556 | 0.1776656 | 0.1288094 | 0.2142429 | 0 | met |
| scored-speakers | 2945 | 0.1852482 | 0.01275633 | 0.1724919 | 0.1241429 | 0.2128059 | 0 | met |

**4. Verdict.** **positive in all five scenarios.** Ordinary lead ranged from 0.17171 to 0.17867. It was positive in all five scenarios.

**5. Limit.** These scenarios do not bound all missing answers. The imputed ratings have unknown reliability. The original corrected-lead decision uses the original data and calibration. Observed pleasantness differences between the two roles could reverse within the earlier coverage bounds. This check evaluates prediction of the role under role-blind scenarios.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-talk-missing.json](../../../docs/exchange/r42/block-39/results/TP160-talk-missing.json) · [w39_week42_talk_sensitivity_registration.json](../../../scripts/w39_week42_talk_sensitivity_registration.json) · [w39_week42_talk_sensitivity.py](../../../scripts/w39_week42_talk_sensitivity.py) · [R42-TP160-talk-coverage.md](../../../docs/exchange/r48/R42-TP160-talk-coverage.md) · [R42-TP160-talk.md](../../../docs/exchange/r48/R42-TP160-talk.md) · [Report builder](../../../scripts/r48_reports.py)
