# R42-TP225-final · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using masked layer 4 last usable token. Elapsed 1873.266 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1947487 | 0.9098167 | 0 | 0.1012935 |
| events | 2 | cone | 40 | 0.1319444 | 0.5693344 | 0 | 0.1345021 |
| events | 2 | hard | 40 | 0.1504114 | 0.9212183 | 0 | 0.5082724 |
| events | 2 | simplex | 40 | -0.2911676 | 0.1445878 | 0 | 0.9249742 |
| events | 3 | PCA | 5 | 0.2241339 | 0.8312548 | 0 | 0.09521524 |
| events | 3 | cone | 40 | 0.1888054 | 0.6677406 | 0 | 0.1558394 |
| events | 3 | hard | 40 | 0.1744611 | 0.8782802 | 0 | 0.5546423 |
| events | 3 | simplex | 40 | -0.1608941 | 0.08767065 | 0 | 0.9875309 |
| events | 4 | PCA | 5 | 0.2496594 | 0.8088396 | 0 | 0.09209676 |
| events | 4 | cone | 40 | 0.2249864 | 0.7056372 | 0 | 0.1484453 |
| events | 4 | hard | 40 | 0.1912605 | 0.8823364 | 0 | 0.5005169 |
| events | 4 | simplex | 40 | -0.06602943 | 0.174196 | 0 | 0.9905799 |
| events | 6 | PCA | 5 | 0.2906253 | 0.7820039 | 0 | 0.0934528 |
| events | 6 | cone | 40 | 0.2681902 | 0.6593578 | 0 | 0.1759384 |
| events | 6 | hard | 40 | 0.216949 | 0.8135591 | 0 | 0.6279637 |
| events | 6 | simplex | 40 | 0.02468195 | 0.2281326 | 0 | 1.149621 |
| events | 8 | PCA | 5 | 0.3266779 | 0.7649375 | 0 | 0.0982259 |
| events | 8 | cone | 40 | 0.3051718 | 0.6444923 | 0 | 0.1801669 |
| events | 8 | hard | 40 | 0.2409009 | 0.8390237 | 0.025 | 0.6237275 |
| events | 8 | simplex | 40 | 0.07897295 | 0.2621589 | 0 | 1.205375 |
| events | 10 | PCA | 5 | 0.3583905 | 0.7439085 | 0 | 0.100861 |
| events | 10 | cone | 40 | 0.3390489 | 0.6014282 | 0 | 0.2103193 |
| events | 10 | hard | 40 | 0.2599766 | 0.8371061 | 0.075 | 0.7226961 |
| events | 10 | simplex | 40 | 0.1155414 | 0.2810008 | 0 | 1.382155 |
| events | 14 | PCA | 5 | 0.4112869 | 0.690398 | 0 | 0.0938009 |
| events | 14 | cone | 40 | 0.3946138 | 0.5582199 | 0 | 0.2520844 |
| events | 14 | hard | 40 | 0.2927252 | 0.8348505 | 0.025 | 0.8543376 |
| events | 14 | simplex | 40 | 0.1684946 | 0.3012988 | 0 | 1.580397 |
| events | 20 | PCA | 5 | 0.4736972 | 0.6342908 | 0 | 0.091355 |
| events | 20 | cone | 40 | 0.4581545 | 0.5389628 | 0 | 0.3260448 |
| events | 20 | hard | 40 | 0.3277547 | 0.8468965 | 0.025 | 0.9521036 |
| events | 20 | simplex | 40 | 0.2207268 | 0.3459146 | 0 | 2.033318 |
| events | 32 | PCA | 5 | 0.5720563 | 0.5032252 | 0 | 0.09496388 |
| events | 32 | cone | 40 | 0.5500487 | 0.4796958 | 0 | 0.4977135 |
| events | 32 | hard | 40 | 0.3686406 | 0.8508009 | 0.325 | 1.336036 |
| events | 32 | simplex | 40 | 0.2782503 | 0.4038141 | 0 | 2.95262 |
| isear | 2 | PCA | 5 | 0.3797774 | 0.9415295 | 0 | 0.0975502 |
| isear | 2 | cone | 40 | 0.291618 | 0.9406244 | 0 | 0.1445286 |
| isear | 2 | hard | 40 | 0.09317136 | 0.8005835 | 0 | 0.5663576 |
| isear | 2 | simplex | 40 | -0.1560401 | 0.1165985 | 0 | 0.9326126 |
| isear | 3 | PCA | 5 | 0.4359497 | 0.9235071 | 0 | 0.09779234 |
| isear | 3 | cone | 40 | 0.4138097 | 0.8270509 | 0 | 0.1654864 |
| isear | 3 | hard | 40 | 0.1540285 | 0.8976106 | 0 | 0.6274205 |
| isear | 3 | simplex | 40 | -0.07940917 | 0.1875003 | 0 | 1.059315 |
| isear | 4 | PCA | 5 | 0.4842163 | 0.9114184 | 0 | 0.09828732 |
| isear | 4 | cone | 40 | 0.4541961 | 0.7492573 | 0 | 0.1568014 |
| isear | 4 | hard | 40 | 0.2792634 | 0.88921 | 0 | 0.5547525 |
| isear | 4 | simplex | 40 | -0.008399675 | 0.2228627 | 0 | 1.034272 |
| isear | 6 | PCA | 5 | 0.5442941 | 0.8990852 | 0 | 0.09840504 |
| isear | 6 | cone | 40 | 0.5203708 | 0.672562 | 0 | 0.1868367 |
| isear | 6 | hard | 40 | 0.3933803 | 0.912638 | 0.05 | 0.6818219 |
| isear | 6 | simplex | 40 | 0.07889353 | 0.2843231 | 0 | 1.203057 |
| isear | 8 | PCA | 5 | 0.6030615 | 0.8826233 | 0 | 0.101429 |
| isear | 8 | cone | 40 | 0.5729935 | 0.6227615 | 0 | 0.1970918 |
| isear | 8 | hard | 40 | 0.432861 | 0.9189304 | 0 | 0.6799783 |
| isear | 8 | simplex | 40 | 0.1473314 | 0.3072245 | 0 | 1.284096 |
| isear | 10 | PCA | 5 | 0.6430455 | 0.8712738 | 0 | 0.1062231 |
| isear | 10 | cone | 40 | 0.6238136 | 0.6215258 | 0 | 0.2269187 |
| isear | 10 | hard | 40 | 0.4551274 | 0.9345814 | 0.025 | 0.8029875 |
| isear | 10 | simplex | 40 | 0.1848603 | 0.343892 | 0 | 1.451651 |
| isear | 14 | PCA | 5 | 0.6905871 | 0.8453855 | 0 | 0.102049 |
| isear | 14 | cone | 40 | 0.6784076 | 0.5608194 | 0 | 0.2693451 |
| isear | 14 | hard | 40 | 0.4831593 | 0.8918612 | 0 | 0.8953427 |
| isear | 14 | simplex | 40 | 0.2465394 | 0.3402526 | 0 | 1.698586 |
| isear | 20 | PCA | 5 | 0.739624 | 0.7963461 | 0 | 0.09869452 |
| isear | 20 | cone | 40 | 0.7280811 | 0.5274754 | 0 | 0.3618227 |
| isear | 20 | hard | 40 | 0.5136823 | 0.8745827 | 0.025 | 1.049937 |
| isear | 20 | simplex | 40 | 0.3112615 | 0.3875961 | 0 | 2.185413 |
| isear | 32 | PCA | 5 | 0.8036453 | 0.6682925 | 0 | 0.1077224 |
| isear | 32 | cone | 40 | 0.7907644 | 0.4800223 | 0 | 0.5254536 |
| isear | 32 | hard | 40 | 0.5417916 | 0.862285 | 0.175 | 1.455014 |
| isear | 32 | simplex | 40 | 0.4120856 | 0.4251949 | 0 | 3.232553 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-final.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-final.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
