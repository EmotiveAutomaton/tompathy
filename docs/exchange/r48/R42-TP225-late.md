# R42-TP225-late · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using masked layer 5 content mean. Elapsed 1794.896 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.175478 | 0.9614262 | 0 | 0.08995728 |
| events | 2 | cone | 40 | 0.1290337 | 0.8200026 | 0 | 0.1276394 |
| events | 2 | hard | 40 | 0.07656361 | 0.9850472 | 0.025 | 0.4592614 |
| events | 2 | simplex | 40 | -0.1994402 | 0.05893144 | 0 | 0.8611853 |
| events | 3 | PCA | 5 | 0.2272483 | 0.9449778 | 0 | 0.0864174 |
| events | 3 | cone | 40 | 0.1897806 | 0.8065197 | 0 | 0.1474266 |
| events | 3 | hard | 40 | 0.1066475 | 0.7734844 | 0.025 | 0.5104132 |
| events | 3 | simplex | 40 | -0.1304691 | 0.1373534 | 0 | 0.9683186 |
| events | 4 | PCA | 5 | 0.2659559 | 0.9321518 | 0 | 0.0891483 |
| events | 4 | cone | 40 | 0.230024 | 0.6842696 | 0 | 0.1392363 |
| events | 4 | hard | 40 | 0.1286285 | 0.821626 | 0 | 0.4610755 |
| events | 4 | simplex | 40 | -0.05541632 | 0.1577904 | 0 | 0.9355022 |
| events | 6 | PCA | 5 | 0.3374576 | 0.9115445 | 0 | 0.08378886 |
| events | 6 | cone | 40 | 0.310422 | 0.6628515 | 0 | 0.1650093 |
| events | 6 | hard | 40 | 0.1695557 | 0.8422593 | 0 | 0.5701404 |
| events | 6 | simplex | 40 | 0.02620076 | 0.1972453 | 0 | 1.049113 |
| events | 8 | PCA | 5 | 0.3920136 | 0.8973012 | 0 | 0.08509682 |
| events | 8 | cone | 40 | 0.365487 | 0.6115093 | 0 | 0.1729471 |
| events | 8 | hard | 40 | 0.195679 | 0.8614924 | 0.025 | 0.5549374 |
| events | 8 | simplex | 40 | 0.08775477 | 0.2329089 | 0 | 1.145225 |
| events | 10 | PCA | 5 | 0.4356931 | 0.860531 | 0 | 0.0907407 |
| events | 10 | cone | 40 | 0.4126188 | 0.5669163 | 0 | 0.202077 |
| events | 10 | hard | 40 | 0.2107416 | 0.8406035 | 0 | 0.6744559 |
| events | 10 | simplex | 40 | 0.1263643 | 0.2391803 | 0 | 1.334467 |
| events | 14 | PCA | 5 | 0.5028423 | 0.7453378 | 0 | 0.09080118 |
| events | 14 | cone | 40 | 0.48414 | 0.525033 | 0 | 0.2388806 |
| events | 14 | hard | 40 | 0.231766 | 0.7830223 | 0.05 | 0.7879566 |
| events | 14 | simplex | 40 | 0.1841071 | 0.2646726 | 0 | 1.515415 |
| events | 20 | PCA | 5 | 0.5762008 | 0.6806507 | 0 | 0.08989532 |
| events | 20 | cone | 40 | 0.5593484 | 0.4884349 | 0 | 0.3182161 |
| events | 20 | hard | 40 | 0.2529948 | 0.7719509 | 0.2 | 0.9218554 |
| events | 20 | simplex | 40 | 0.2371386 | 0.3005742 | 0 | 1.942443 |
| events | 32 | PCA | 5 | 0.6750082 | 0.6146784 | 0 | 0.0951728 |
| events | 32 | cone | 40 | 0.6556334 | 0.4397728 | 0 | 0.4749134 |
| events | 32 | hard | 40 | 0.2802627 | 0.7462717 | 0.475 | 1.295012 |
| events | 32 | simplex | 40 | 0.2965148 | 0.3339015 | 0 | 2.809526 |
| isear | 2 | PCA | 5 | 0.1748823 | 0.9635566 | 0 | 0.09533924 |
| isear | 2 | cone | 40 | 0.1324292 | 0.8089337 | 0 | 0.1382781 |
| isear | 2 | hard | 40 | 0.06188049 | 0.8281514 | 0 | 0.509279 |
| isear | 2 | simplex | 40 | -0.185572 | 0.08886223 | 0 | 0.9041391 |
| isear | 3 | PCA | 5 | 0.2423668 | 0.9540463 | 0 | 0.09222636 |
| isear | 3 | cone | 40 | 0.1962357 | 0.8142001 | 0 | 0.1544539 |
| isear | 3 | hard | 40 | 0.1104496 | 0.9296552 | 0 | 0.5832516 |
| isear | 3 | simplex | 40 | -0.1121796 | 0.1584188 | 0 | 0.9937501 |
| isear | 4 | PCA | 5 | 0.2923465 | 0.9188245 | 0 | 0.09108568 |
| isear | 4 | cone | 40 | 0.2490715 | 0.7146405 | 0 | 0.1488369 |
| isear | 4 | hard | 40 | 0.1314843 | 0.8435514 | 0 | 0.4960043 |
| isear | 4 | simplex | 40 | -0.04323879 | 0.1869522 | 0 | 0.9772752 |
| isear | 6 | PCA | 5 | 0.3483648 | 0.9044988 | 0 | 0.09667916 |
| isear | 6 | cone | 40 | 0.3245544 | 0.6725844 | 0 | 0.1801679 |
| isear | 6 | hard | 40 | 0.1739287 | 0.857339 | 0 | 0.6448531 |
| isear | 6 | simplex | 40 | 0.03170773 | 0.1851545 | 0 | 1.146756 |
| isear | 8 | PCA | 5 | 0.3990012 | 0.8712185 | 0 | 0.09413116 |
| isear | 8 | cone | 40 | 0.3772391 | 0.618431 | 0 | 0.1953072 |
| isear | 8 | hard | 40 | 0.2030872 | 0.8318477 | 0 | 0.6559497 |
| isear | 8 | simplex | 40 | 0.08619959 | 0.2411175 | 0 | 1.248521 |
| isear | 10 | PCA | 5 | 0.4566383 | 0.8443222 | 0 | 0.09953752 |
| isear | 10 | cone | 40 | 0.4278056 | 0.5619312 | 0 | 0.224945 |
| isear | 10 | hard | 40 | 0.224603 | 0.8150181 | 0.025 | 0.7822034 |
| isear | 10 | simplex | 40 | 0.1274001 | 0.257695 | 0 | 1.440787 |
| isear | 14 | PCA | 5 | 0.519232 | 0.7759027 | 0 | 0.09682256 |
| isear | 14 | cone | 40 | 0.5048078 | 0.5164132 | 0 | 0.2730186 |
| isear | 14 | hard | 40 | 0.25775 | 0.7918431 | 0.05 | 0.90666 |
| isear | 14 | simplex | 40 | 0.1771728 | 0.2737527 | 0 | 1.716271 |
| isear | 20 | PCA | 5 | 0.6057971 | 0.7265213 | 0 | 0.09969286 |
| isear | 20 | cone | 40 | 0.5869008 | 0.4865799 | 0 | 0.3442763 |
| isear | 20 | hard | 40 | 0.2939038 | 0.7723042 | 0.15 | 1.050146 |
| isear | 20 | simplex | 40 | 0.2290916 | 0.3020782 | 0 | 2.126194 |
| isear | 32 | PCA | 5 | 0.7007431 | 0.622811 | 0 | 0.1024166 |
| isear | 32 | cone | 40 | 0.6825375 | 0.445317 | 0 | 0.5083762 |
| isear | 32 | hard | 40 | 0.3266776 | 0.7366783 | 0.375 | 1.428846 |
| isear | 32 | simplex | 40 | 0.2905571 | 0.3369968 | 0 | 3.179827 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-late.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-late.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
