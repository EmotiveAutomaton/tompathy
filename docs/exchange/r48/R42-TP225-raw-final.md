# R42-TP225-raw-final · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using raw layer 4 last usable token. Elapsed 1893.178 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1948501 | 0.9165062 | 0 | 0.09826542 |
| events | 2 | cone | 40 | 0.1321359 | 0.5677025 | 0 | 0.1265222 |
| events | 2 | hard | 40 | 0.150678 | 0.9211518 | 0 | 0.5045734 |
| events | 2 | simplex | 40 | -0.2911964 | 0.1437288 | 0 | 0.8464148 |
| events | 3 | PCA | 5 | 0.2243386 | 0.8439685 | 0 | 0.09404006 |
| events | 3 | cone | 40 | 0.1889228 | 0.6782493 | 0 | 0.1461184 |
| events | 3 | hard | 40 | 0.174732 | 0.8771771 | 0 | 0.5559571 |
| events | 3 | simplex | 40 | -0.1607975 | 0.08762194 | 0 | 0.9282208 |
| events | 4 | PCA | 5 | 0.2497602 | 0.834338 | 0 | 0.088928 |
| events | 4 | cone | 40 | 0.2251422 | 0.7040079 | 0 | 0.139508 |
| events | 4 | hard | 40 | 0.1916622 | 0.8890389 | 0 | 0.5042386 |
| events | 4 | simplex | 40 | -0.06527602 | 0.1734627 | 0 | 0.9312997 |
| events | 6 | PCA | 5 | 0.2906192 | 0.7925431 | 0 | 0.08788776 |
| events | 6 | cone | 40 | 0.2681554 | 0.6601446 | 0 | 0.1635713 |
| events | 6 | hard | 40 | 0.2175906 | 0.814099 | 0 | 0.6208379 |
| events | 6 | simplex | 40 | 0.02516045 | 0.2285936 | 0 | 1.04281 |
| events | 8 | PCA | 5 | 0.3265678 | 0.7760928 | 0 | 0.0978536 |
| events | 8 | cone | 40 | 0.3050907 | 0.6409905 | 0 | 0.167293 |
| events | 8 | hard | 40 | 0.2413892 | 0.8352569 | 0.025 | 0.6148801 |
| events | 8 | simplex | 40 | 0.07984467 | 0.2623719 | 0 | 1.09768 |
| events | 10 | PCA | 5 | 0.3582464 | 0.7571211 | 0 | 0.09099904 |
| events | 10 | cone | 40 | 0.3387742 | 0.6052269 | 0 | 0.203053 |
| events | 10 | hard | 40 | 0.2602557 | 0.8374609 | 0.075 | 0.735359 |
| events | 10 | simplex | 40 | 0.1156354 | 0.281242 | 0 | 1.325355 |
| events | 14 | PCA | 5 | 0.411227 | 0.7006596 | 0 | 0.0956323 |
| events | 14 | cone | 40 | 0.3945923 | 0.5602424 | 0 | 0.2406454 |
| events | 14 | hard | 40 | 0.2928048 | 0.8381025 | 0.025 | 0.8586161 |
| events | 14 | simplex | 40 | 0.1684222 | 0.3012115 | 0 | 1.527031 |
| events | 20 | PCA | 5 | 0.4736969 | 0.6362181 | 0 | 0.09822676 |
| events | 20 | cone | 40 | 0.4582325 | 0.5337698 | 0 | 0.319834 |
| events | 20 | hard | 40 | 0.32828 | 0.8497871 | 0 | 0.9755366 |
| events | 20 | simplex | 40 | 0.2209592 | 0.3481861 | 0 | 1.964257 |
| events | 32 | PCA | 5 | 0.5720058 | 0.5219676 | 0 | 0.1006963 |
| events | 32 | cone | 40 | 0.5502084 | 0.4822834 | 0 | 0.4788154 |
| events | 32 | hard | 40 | 0.3691099 | 0.8452929 | 0.25 | 1.326317 |
| events | 32 | simplex | 40 | 0.2783351 | 0.404497 | 0 | 2.763619 |
| isear | 2 | PCA | 5 | 0.3834611 | 0.9286114 | 0 | 0.1002197 |
| isear | 2 | cone | 40 | 0.3211829 | 0.9429606 | 0 | 0.1463807 |
| isear | 2 | hard | 40 | 0.09352435 | 0.7805501 | 0 | 0.5422614 |
| isear | 2 | simplex | 40 | -0.156738 | 0.1091363 | 0 | 1.024811 |
| isear | 3 | PCA | 5 | 0.4373177 | 0.9236569 | 0 | 0.09914938 |
| isear | 3 | cone | 40 | 0.4164641 | 0.8209849 | 0 | 0.171184 |
| isear | 3 | hard | 40 | 0.1546397 | 0.891105 | 0 | 0.6269555 |
| isear | 3 | simplex | 40 | -0.08038455 | 0.1857429 | 0 | 1.133032 |
| isear | 4 | PCA | 5 | 0.4871452 | 0.9209266 | 0 | 0.09919178 |
| isear | 4 | cone | 40 | 0.4573137 | 0.7174318 | 0 | 0.1625287 |
| isear | 4 | hard | 40 | 0.2781292 | 0.907299 | 0 | 0.5414177 |
| isear | 4 | simplex | 40 | -0.009613516 | 0.2347182 | 0 | 1.097414 |
| isear | 6 | PCA | 5 | 0.5484855 | 0.9158245 | 0 | 0.09752948 |
| isear | 6 | cone | 40 | 0.5238593 | 0.6983102 | 0 | 0.1937163 |
| isear | 6 | hard | 40 | 0.4014195 | 0.9075054 | 0.05 | 0.6764945 |
| isear | 6 | simplex | 40 | 0.07930651 | 0.2822128 | 0 | 1.270899 |
| isear | 8 | PCA | 5 | 0.6047388 | 0.9126262 | 0 | 0.09504354 |
| isear | 8 | cone | 40 | 0.5777585 | 0.6426797 | 0 | 0.2067082 |
| isear | 8 | hard | 40 | 0.4368755 | 0.9084753 | 0 | 0.6761631 |
| isear | 8 | simplex | 40 | 0.1475431 | 0.3080106 | 0 | 1.387666 |
| isear | 10 | PCA | 5 | 0.6454774 | 0.9082922 | 0 | 0.097624 |
| isear | 10 | cone | 40 | 0.6239028 | 0.6038752 | 0 | 0.2417451 |
| isear | 10 | hard | 40 | 0.4569206 | 0.9264281 | 0.025 | 0.8083911 |
| isear | 10 | simplex | 40 | 0.1861962 | 0.3385975 | 0 | 1.584186 |
| isear | 14 | PCA | 5 | 0.6910716 | 0.888914 | 0 | 0.1022891 |
| isear | 14 | cone | 40 | 0.6795797 | 0.5677979 | 0 | 0.2899172 |
| isear | 14 | hard | 40 | 0.4851971 | 0.8738121 | 0 | 0.9527139 |
| isear | 14 | simplex | 40 | 0.24775 | 0.3439737 | 0 | 1.899111 |
| isear | 20 | PCA | 5 | 0.7410409 | 0.7747947 | 0 | 0.1014463 |
| isear | 20 | cone | 40 | 0.7277189 | 0.5198226 | 0 | 0.3845764 |
| isear | 20 | hard | 40 | 0.5161459 | 0.8649177 | 0.025 | 1.095574 |
| isear | 20 | simplex | 40 | 0.3131901 | 0.3860995 | 0 | 2.384484 |
| isear | 32 | PCA | 5 | 0.8047457 | 0.6520297 | 0 | 0.1023119 |
| isear | 32 | cone | 40 | 0.7900135 | 0.481649 | 0 | 0.5576538 |
| isear | 32 | hard | 40 | 0.54292 | 0.8463288 | 0.15 | 1.543948 |
| isear | 32 | simplex | 40 | 0.4150152 | 0.4235052 | 0 | 3.472409 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-raw-final.json](../../../docs/exchange/r42/dec19c/block-200/results/TP225-raw-final.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-200/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
