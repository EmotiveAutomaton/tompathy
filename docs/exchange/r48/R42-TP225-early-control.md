# R42-TP225-early-control · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using length-control layer 2 content mean. Elapsed 2545.124 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1874632 | 0.9618472 | 0 | 0.1047531 |
| events | 2 | cone | 40 | 0.1396858 | 0.9214884 | 0 | 0.1713661 |
| events | 2 | hard | 40 | 0.09235699 | 0.9913006 | 0.025 | 0.5371547 |
| events | 2 | simplex | 40 | -0.2365539 | 0.08140894 | 0 | 1.196765 |
| events | 3 | PCA | 5 | 0.2317218 | 0.932688 | 0 | 0.1100517 |
| events | 3 | cone | 40 | 0.1984308 | 0.7921493 | 0 | 0.1896745 |
| events | 3 | hard | 40 | 0.1268143 | 0.902046 | 0.05 | 0.6238751 |
| events | 3 | simplex | 40 | -0.1605657 | 0.1370659 | 0 | 1.309986 |
| events | 4 | PCA | 5 | 0.2663678 | 0.9191494 | 0 | 0.1014875 |
| events | 4 | cone | 40 | 0.2385494 | 0.7468248 | 0 | 0.1815035 |
| events | 4 | hard | 40 | 0.1572799 | 0.8844726 | 0 | 0.5459959 |
| events | 4 | simplex | 40 | -0.06957502 | 0.146287 | 0 | 1.266409 |
| events | 6 | PCA | 5 | 0.323009 | 0.8839817 | 0 | 0.1056528 |
| events | 6 | cone | 40 | 0.2971409 | 0.6944577 | 0 | 0.222882 |
| events | 6 | hard | 40 | 0.1983201 | 0.9200742 | 0.025 | 0.6726757 |
| events | 6 | simplex | 40 | 0.01973521 | 0.1779102 | 0 | 1.466276 |
| events | 8 | PCA | 5 | 0.3705816 | 0.8381229 | 0 | 0.1041147 |
| events | 8 | cone | 40 | 0.3471169 | 0.6586421 | 0 | 0.2387253 |
| events | 8 | hard | 40 | 0.219542 | 0.8728862 | 0 | 0.7059896 |
| events | 8 | simplex | 40 | 0.08111653 | 0.2319525 | 0 | 1.594513 |
| events | 10 | PCA | 5 | 0.4114446 | 0.8277571 | 0 | 0.1082275 |
| events | 10 | cone | 40 | 0.3900847 | 0.6039442 | 0 | 0.27401 |
| events | 10 | hard | 40 | 0.2324943 | 0.8514826 | 0 | 0.8345073 |
| events | 10 | simplex | 40 | 0.1178386 | 0.2427779 | 0 | 1.806245 |
| events | 14 | PCA | 5 | 0.4697002 | 0.7582458 | 0 | 0.1088429 |
| events | 14 | cone | 40 | 0.4519927 | 0.545185 | 0 | 0.3261466 |
| events | 14 | hard | 40 | 0.2510759 | 0.8262229 | 0.05 | 0.9674604 |
| events | 14 | simplex | 40 | 0.1743917 | 0.2597837 | 0 | 2.077806 |
| events | 20 | PCA | 5 | 0.5354735 | 0.6780404 | 0 | 0.1117026 |
| events | 20 | cone | 40 | 0.5195784 | 0.4821964 | 0 | 0.4106371 |
| events | 20 | hard | 40 | 0.2704469 | 0.7897411 | 0.125 | 1.115113 |
| events | 20 | simplex | 40 | 0.2263583 | 0.2886263 | 0 | 2.563275 |
| events | 32 | PCA | 5 | 0.6308421 | 0.560137 | 0 | 0.1091803 |
| events | 32 | cone | 40 | 0.6123641 | 0.4316061 | 0 | 0.6135589 |
| events | 32 | hard | 40 | 0.2929917 | 0.7384713 | 0.575 | 1.553185 |
| events | 32 | simplex | 40 | 0.2834184 | 0.3147494 | 0 | 3.664545 |
| isear | 2 | PCA | 5 | 0.1754745 | 0.9739924 | 0 | 0.125667 |
| isear | 2 | cone | 40 | 0.1552374 | 0.9774123 | 0 | 0.2326596 |
| isear | 2 | hard | 40 | 0.09572611 | 0.9908902 | 0 | 0.7033294 |
| isear | 2 | simplex | 40 | -0.2393083 | 0.1055741 | 0 | 1.614792 |
| isear | 3 | PCA | 5 | 0.2276069 | 0.9610693 | 0 | 0.1260408 |
| isear | 3 | cone | 40 | 0.1948214 | 0.808166 | 0 | 0.2602828 |
| isear | 3 | hard | 40 | 0.1388798 | 0.9500564 | 0 | 0.7950105 |
| isear | 3 | simplex | 40 | -0.1450807 | 0.1542443 | 0 | 1.769165 |
| isear | 4 | PCA | 5 | 0.266777 | 0.9287007 | 0 | 0.1224996 |
| isear | 4 | cone | 40 | 0.2415309 | 0.6733765 | 0 | 0.2558704 |
| isear | 4 | hard | 40 | 0.1582768 | 0.9054898 | 0 | 0.7492503 |
| isear | 4 | simplex | 40 | -0.0677282 | 0.1801931 | 0 | 1.766517 |
| isear | 6 | PCA | 5 | 0.3334694 | 0.9327332 | 0 | 0.1174754 |
| isear | 6 | cone | 40 | 0.3041763 | 0.6843901 | 0 | 0.300833 |
| isear | 6 | hard | 40 | 0.1853603 | 0.8729728 | 0 | 0.885874 |
| isear | 6 | simplex | 40 | 0.005919224 | 0.1832486 | 0 | 1.952326 |
| isear | 8 | PCA | 5 | 0.3749868 | 0.9183708 | 0 | 0.1259869 |
| isear | 8 | cone | 40 | 0.3536116 | 0.6413423 | 0 | 0.3223048 |
| isear | 8 | hard | 40 | 0.206192 | 0.8668764 | 0 | 0.9026777 |
| isear | 8 | simplex | 40 | 0.06441622 | 0.2173525 | 0 | 2.123056 |
| isear | 10 | PCA | 5 | 0.4083465 | 0.9015845 | 0 | 0.1263427 |
| isear | 10 | cone | 40 | 0.3910508 | 0.5942794 | 0 | 0.3595737 |
| isear | 10 | hard | 40 | 0.2229104 | 0.8466802 | 0 | 1.039382 |
| isear | 10 | simplex | 40 | 0.1102819 | 0.2516693 | 0 | 2.33952 |
| isear | 14 | PCA | 5 | 0.4679712 | 0.8485236 | 0 | 0.1177692 |
| isear | 14 | cone | 40 | 0.4521555 | 0.5408734 | 0 | 0.4282726 |
| isear | 14 | hard | 40 | 0.2534932 | 0.8355687 | 0 | 1.183793 |
| isear | 14 | simplex | 40 | 0.1593101 | 0.2651809 | 0 | 2.681913 |
| isear | 20 | PCA | 5 | 0.5379891 | 0.7333499 | 0 | 0.1224707 |
| isear | 20 | cone | 40 | 0.523204 | 0.4822416 | 0 | 0.5463894 |
| isear | 20 | hard | 40 | 0.2853371 | 0.8111796 | 0.1 | 1.375267 |
| isear | 20 | simplex | 40 | 0.2100199 | 0.2831776 | 0 | 3.304143 |
| isear | 32 | PCA | 5 | 0.6377905 | 0.6422131 | 0 | 0.1255219 |
| isear | 32 | cone | 40 | 0.621208 | 0.4313151 | 0 | 0.7561239 |
| isear | 32 | hard | 40 | 0.3191955 | 0.7828537 | 0.125 | 1.89062 |
| isear | 32 | simplex | 40 | 0.2715037 | 0.3242281 | 0 | 4.658203 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-early-control.json](../../../docs/exchange/r42/dec19c/block-200/results/TP225-early-control.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-200/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
