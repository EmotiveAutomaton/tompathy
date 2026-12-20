# R42-TP225-match-final · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using length-control layer 4 last usable token. Elapsed 1840.368 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1946847 | 0.9115568 | 0 | 0.08844116 |
| events | 2 | cone | 40 | 0.1321208 | 0.5665108 | 0 | 0.127029 |
| events | 2 | hard | 40 | 0.1504686 | 0.921147 | 0 | 0.449802 |
| events | 2 | simplex | 40 | -0.291008 | 0.1448784 | 0 | 0.8741409 |
| events | 3 | PCA | 5 | 0.2242087 | 0.8332059 | 0 | 0.08999694 |
| events | 3 | cone | 40 | 0.188733 | 0.6801324 | 0 | 0.1457743 |
| events | 3 | hard | 40 | 0.1744594 | 0.8854481 | 0 | 0.5115663 |
| events | 3 | simplex | 40 | -0.1608259 | 0.08783911 | 0 | 0.9872008 |
| events | 4 | PCA | 5 | 0.2496522 | 0.8298232 | 0 | 0.08926552 |
| events | 4 | cone | 40 | 0.225044 | 0.7100762 | 0 | 0.1398647 |
| events | 4 | hard | 40 | 0.19145 | 0.8715128 | 0 | 0.451435 |
| events | 4 | simplex | 40 | -0.06672813 | 0.1728008 | 0 | 0.9670619 |
| events | 6 | PCA | 5 | 0.2906426 | 0.7921366 | 0 | 0.09854614 |
| events | 6 | cone | 40 | 0.2679711 | 0.6647228 | 0 | 0.1674043 |
| events | 6 | hard | 40 | 0.2167667 | 0.8123878 | 0 | 0.5728355 |
| events | 6 | simplex | 40 | 0.02490931 | 0.2279636 | 0 | 1.112954 |
| events | 8 | PCA | 5 | 0.3266056 | 0.753886 | 0 | 0.09596956 |
| events | 8 | cone | 40 | 0.3052038 | 0.6418137 | 0 | 0.1748135 |
| events | 8 | hard | 40 | 0.2407701 | 0.8280437 | 0.025 | 0.5895703 |
| events | 8 | simplex | 40 | 0.0798236 | 0.2629503 | 0 | 1.196072 |
| events | 10 | PCA | 5 | 0.3583408 | 0.7452489 | 0 | 0.09336428 |
| events | 10 | cone | 40 | 0.3389661 | 0.6127519 | 0 | 0.2039891 |
| events | 10 | hard | 40 | 0.2600679 | 0.844736 | 0.075 | 0.7004174 |
| events | 10 | simplex | 40 | 0.1160734 | 0.2827596 | 0 | 1.363705 |
| events | 14 | PCA | 5 | 0.4114402 | 0.689801 | 0 | 0.09905536 |
| events | 14 | cone | 40 | 0.3946327 | 0.5599854 | 0 | 0.24369 |
| events | 14 | hard | 40 | 0.2926818 | 0.8336195 | 0.025 | 0.8148687 |
| events | 14 | simplex | 40 | 0.1679575 | 0.3019993 | 0 | 1.59673 |
| events | 20 | PCA | 5 | 0.4736128 | 0.6201091 | 0 | 0.09439134 |
| events | 20 | cone | 40 | 0.4582136 | 0.5331972 | 0 | 0.3168237 |
| events | 20 | hard | 40 | 0.3278127 | 0.8532052 | 0.025 | 0.9371572 |
| events | 20 | simplex | 40 | 0.2207266 | 0.3450881 | 0 | 1.999824 |
| events | 32 | PCA | 5 | 0.571876 | 0.5126063 | 0 | 0.0943974 |
| events | 32 | cone | 40 | 0.5500016 | 0.4827215 | 0 | 0.4775309 |
| events | 32 | hard | 40 | 0.368882 | 0.8424909 | 0.275 | 1.309489 |
| events | 32 | simplex | 40 | 0.2780914 | 0.4030745 | 0 | 2.864872 |
| isear | 2 | PCA | 5 | 0.3821099 | 0.9324941 | 0 | 0.09111258 |
| isear | 2 | cone | 40 | 0.3092365 | 0.9400118 | 0 | 0.1372873 |
| isear | 2 | hard | 40 | 0.09289328 | 0.7994503 | 0 | 0.5635844 |
| isear | 2 | simplex | 40 | -0.1575798 | 0.1122043 | 0 | 0.9296414 |
| isear | 3 | PCA | 5 | 0.4365659 | 0.9303974 | 0 | 0.0911387 |
| isear | 3 | cone | 40 | 0.4149545 | 0.8334193 | 0 | 0.1591709 |
| isear | 3 | hard | 40 | 0.1555672 | 0.9037855 | 0 | 0.619633 |
| isear | 3 | simplex | 40 | -0.0786513 | 0.1869547 | 0 | 1.013293 |
| isear | 4 | PCA | 5 | 0.4854869 | 0.9243873 | 0 | 0.0887264 |
| isear | 4 | cone | 40 | 0.4549909 | 0.7285002 | 0 | 0.1554909 |
| isear | 4 | hard | 40 | 0.263941 | 0.8726631 | 0 | 0.5669781 |
| isear | 4 | simplex | 40 | -0.007557887 | 0.2331041 | 0 | 1.028596 |
| isear | 6 | PCA | 5 | 0.5447864 | 0.916498 | 0 | 0.09580892 |
| isear | 6 | cone | 40 | 0.521613 | 0.7099551 | 0 | 0.1838583 |
| isear | 6 | hard | 40 | 0.4030509 | 0.9087949 | 0.05 | 0.6932114 |
| isear | 6 | simplex | 40 | 0.07840317 | 0.2836854 | 0 | 1.169206 |
| isear | 8 | PCA | 5 | 0.6026454 | 0.9191019 | 0 | 0.0874414 |
| isear | 8 | cone | 40 | 0.5722302 | 0.6436213 | 0 | 0.1945274 |
| isear | 8 | hard | 40 | 0.4364696 | 0.9294215 | 0 | 0.6924303 |
| isear | 8 | simplex | 40 | 0.1488759 | 0.3021126 | 0 | 1.289022 |
| isear | 10 | PCA | 5 | 0.6438089 | 0.9079326 | 0 | 0.0865151 |
| isear | 10 | cone | 40 | 0.6233768 | 0.6174783 | 0 | 0.2272163 |
| isear | 10 | hard | 40 | 0.4557874 | 0.9328077 | 0.025 | 0.8139707 |
| isear | 10 | simplex | 40 | 0.1852376 | 0.3396699 | 0 | 1.494506 |
| isear | 14 | PCA | 5 | 0.6908007 | 0.8810469 | 0 | 0.1005612 |
| isear | 14 | cone | 40 | 0.6786854 | 0.5661988 | 0 | 0.2737044 |
| isear | 14 | hard | 40 | 0.4849378 | 0.8763522 | 0 | 0.9322471 |
| isear | 14 | simplex | 40 | 0.2465919 | 0.3377889 | 0 | 1.697525 |
| isear | 20 | PCA | 5 | 0.7383992 | 0.837026 | 0 | 0.1007913 |
| isear | 20 | cone | 40 | 0.7271111 | 0.5267519 | 0 | 0.3586507 |
| isear | 20 | hard | 40 | 0.5135851 | 0.8699262 | 0.025 | 1.071184 |
| isear | 20 | simplex | 40 | 0.3119945 | 0.3888028 | 0 | 2.153315 |
| isear | 32 | PCA | 5 | 0.80439 | 0.6579381 | 0 | 0.1019381 |
| isear | 32 | cone | 40 | 0.7900946 | 0.4798477 | 0 | 0.5197067 |
| isear | 32 | hard | 40 | 0.5435534 | 0.8593448 | 0.2 | 1.441947 |
| isear | 32 | simplex | 40 | 0.41424 | 0.4246465 | 0 | 3.172724 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-match-final.json](../../../docs/exchange/r42/dec19c/block-200/results/TP225-match-final.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-200/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
