# R42-TP225-early · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using masked layer 2 content mean. Elapsed 1874.272 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1875148 | 0.9622062 | 0 | 0.09936424 |
| events | 2 | cone | 40 | 0.1396298 | 0.9217085 | 0 | 0.1280053 |
| events | 2 | hard | 40 | 0.09229958 | 0.9916154 | 0.025 | 0.5162788 |
| events | 2 | simplex | 40 | -0.2369962 | 0.0811956 | 0 | 0.8434875 |
| events | 3 | PCA | 5 | 0.2318044 | 0.9334059 | 0 | 0.0920046 |
| events | 3 | cone | 40 | 0.1984239 | 0.7919553 | 0 | 0.151857 |
| events | 3 | hard | 40 | 0.1268425 | 0.9016277 | 0.05 | 0.5691828 |
| events | 3 | simplex | 40 | -0.1607505 | 0.137986 | 0 | 0.9462965 |
| events | 4 | PCA | 5 | 0.266581 | 0.921509 | 0 | 0.100267 |
| events | 4 | cone | 40 | 0.2386784 | 0.74764 | 0 | 0.1429448 |
| events | 4 | hard | 40 | 0.1573552 | 0.8833752 | 0 | 0.4943375 |
| events | 4 | simplex | 40 | -0.06988487 | 0.1441673 | 0 | 0.9195094 |
| events | 6 | PCA | 5 | 0.3231738 | 0.8884013 | 0 | 0.09829736 |
| events | 6 | cone | 40 | 0.2973282 | 0.6970734 | 0 | 0.1727089 |
| events | 6 | hard | 40 | 0.199152 | 0.9181621 | 0.025 | 0.6190722 |
| events | 6 | simplex | 40 | 0.01992092 | 0.1783247 | 0 | 1.088353 |
| events | 8 | PCA | 5 | 0.3706712 | 0.8378279 | 0 | 0.1049902 |
| events | 8 | cone | 40 | 0.347246 | 0.6615344 | 0 | 0.1854089 |
| events | 8 | hard | 40 | 0.2195979 | 0.8829363 | 0 | 0.6134612 |
| events | 8 | simplex | 40 | 0.08084878 | 0.233219 | 0 | 1.184942 |
| events | 10 | PCA | 5 | 0.4118043 | 0.8301629 | 0 | 0.1064322 |
| events | 10 | cone | 40 | 0.3903537 | 0.6001154 | 0 | 0.2104948 |
| events | 10 | hard | 40 | 0.2321185 | 0.8526355 | 0 | 0.7447535 |
| events | 10 | simplex | 40 | 0.1179602 | 0.2417617 | 0 | 1.366428 |
| events | 14 | PCA | 5 | 0.4702286 | 0.7517052 | 0 | 0.09990274 |
| events | 14 | cone | 40 | 0.4523006 | 0.5390479 | 0 | 0.2513799 |
| events | 14 | hard | 40 | 0.251219 | 0.8165499 | 0.05 | 0.8466791 |
| events | 14 | simplex | 40 | 0.1745284 | 0.2603776 | 0 | 1.583475 |
| events | 20 | PCA | 5 | 0.5358749 | 0.6791293 | 0 | 0.1004022 |
| events | 20 | cone | 40 | 0.5197777 | 0.4854697 | 0 | 0.32696 |
| events | 20 | hard | 40 | 0.2703737 | 0.796597 | 0.1 | 0.9599413 |
| events | 20 | simplex | 40 | 0.2267268 | 0.2875629 | 0 | 1.980138 |
| events | 32 | PCA | 5 | 0.631071 | 0.5404028 | 0 | 0.1008456 |
| events | 32 | cone | 40 | 0.612481 | 0.427975 | 0 | 0.4815707 |
| events | 32 | hard | 40 | 0.2930882 | 0.7527715 | 0.575 | 1.327989 |
| events | 32 | simplex | 40 | 0.2837369 | 0.3168437 | 0 | 2.896158 |
| isear | 2 | PCA | 5 | 0.1766454 | 0.9755026 | 0 | 0.09610256 |
| isear | 2 | cone | 40 | 0.1556452 | 0.9795603 | 0 | 0.144442 |
| isear | 2 | hard | 40 | 0.09586857 | 0.9908191 | 0 | 0.5544445 |
| isear | 2 | simplex | 40 | -0.2397069 | 0.1029307 | 0 | 0.9593209 |
| isear | 3 | PCA | 5 | 0.2269924 | 0.9620827 | 0 | 0.1014447 |
| isear | 3 | cone | 40 | 0.1959829 | 0.8125513 | 0 | 0.1678957 |
| isear | 3 | hard | 40 | 0.1390076 | 0.9460618 | 0 | 0.6220105 |
| isear | 3 | simplex | 40 | -0.1465929 | 0.1555631 | 0 | 1.102414 |
| isear | 4 | PCA | 5 | 0.2702571 | 0.9515915 | 0 | 0.1062234 |
| isear | 4 | cone | 40 | 0.2432098 | 0.6899163 | 0 | 0.1566942 |
| isear | 4 | hard | 40 | 0.1589607 | 0.8907537 | 0 | 0.55098 |
| isear | 4 | simplex | 40 | -0.06845664 | 0.1747112 | 0 | 1.054908 |
| isear | 6 | PCA | 5 | 0.3356419 | 0.944025 | 0 | 0.09734746 |
| isear | 6 | cone | 40 | 0.3060017 | 0.70031 | 0 | 0.1929004 |
| isear | 6 | hard | 40 | 0.1865103 | 0.8717029 | 0 | 0.6790508 |
| isear | 6 | simplex | 40 | 0.006362111 | 0.1810461 | 0 | 1.234917 |
| isear | 8 | PCA | 5 | 0.3762338 | 0.9375095 | 0 | 0.09815326 |
| isear | 8 | cone | 40 | 0.3550626 | 0.6424799 | 0 | 0.1989795 |
| isear | 8 | hard | 40 | 0.207407 | 0.8589239 | 0 | 0.6734595 |
| isear | 8 | simplex | 40 | 0.06487323 | 0.2178087 | 0 | 1.307516 |
| isear | 10 | PCA | 5 | 0.4103524 | 0.9326485 | 0 | 0.09292646 |
| isear | 10 | cone | 40 | 0.3927191 | 0.5973517 | 0 | 0.2366589 |
| isear | 10 | hard | 40 | 0.2253571 | 0.8426538 | 0 | 0.8142404 |
| isear | 10 | simplex | 40 | 0.1112034 | 0.2522138 | 0 | 1.523488 |
| isear | 14 | PCA | 5 | 0.4686115 | 0.8684478 | 0 | 0.09472416 |
| isear | 14 | cone | 40 | 0.4532911 | 0.5326355 | 0 | 0.2773828 |
| isear | 14 | hard | 40 | 0.2571626 | 0.8285965 | 0.025 | 0.936597 |
| isear | 14 | simplex | 40 | 0.1592068 | 0.2641158 | 0 | 1.754375 |
| isear | 20 | PCA | 5 | 0.5388286 | 0.7469775 | 0 | 0.09263256 |
| isear | 20 | cone | 40 | 0.5246424 | 0.4804689 | 0 | 0.3662883 |
| isear | 20 | hard | 40 | 0.2916996 | 0.8113987 | 0.125 | 1.07116 |
| isear | 20 | simplex | 40 | 0.2103225 | 0.2874607 | 0 | 2.250752 |
| isear | 32 | PCA | 5 | 0.6372665 | 0.5969628 | 0 | 0.09944824 |
| isear | 32 | cone | 40 | 0.6202574 | 0.4382869 | 0 | 0.5403521 |
| isear | 32 | hard | 40 | 0.3240963 | 0.7822658 | 0.075 | 1.459116 |
| isear | 32 | simplex | 40 | 0.2716651 | 0.324823 | 0 | 3.266487 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-early.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-early.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
