# R42-TP225-shapes · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 1970 development fits with each outer fold sealed. Elapsed 3095.384 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | cone | 30 | 0.09093711 | 0.8223443 | 0 | 0.3435263 |
| events | 2 | hard | 30 | 0.06618677 | 0.9914933 | 0 | 0.8845061 |
| events | 2 | simplex | 30 | -0.2259234 | 0.05499757 | 0 | 2.041726 |
| events | 3 | PCA | 5 | 0.1468784 | 0.9491837 | 0 | 0.13596 |
| events | 3 | cone | 40 | 0.1242467 | 0.9028554 | 0 | 0.3324311 |
| events | 3 | hard | 40 | 0.08907906 | 0.956121 | 0 | 0.8982061 |
| events | 3 | simplex | 40 | -0.1640263 | 0.07599217 | 0 | 1.969636 |
| events | 4 | cone | 30 | 0.1502628 | 0.7491493 | 0 | 0.3423279 |
| events | 4 | hard | 30 | 0.1027823 | 0.8495402 | 0 | 0.8620284 |
| events | 4 | simplex | 30 | -0.1110309 | 0.1072617 | 0 | 2.056931 |
| events | 6 | PCA | 5 | 0.2218451 | 0.8398729 | 0 | 0.149612 |
| events | 6 | cone | 40 | 0.1999199 | 0.6540229 | 0 | 0.3776275 |
| events | 6 | hard | 40 | 0.1235281 | 0.7744465 | 0 | 0.956417 |
| events | 6 | simplex | 40 | -0.0481717 | 0.135734 | 0 | 2.209697 |
| events | 8 | cone | 30 | 0.2405754 | 0.6067561 | 0 | 0.4276368 |
| events | 8 | hard | 30 | 0.1379622 | 0.7996836 | 0 | 1.042131 |
| events | 8 | simplex | 30 | 0.01031409 | 0.1478585 | 0 | 2.58979 |
| events | 10 | PCA | 5 | 0.2951019 | 0.7919823 | 0 | 0.1349983 |
| events | 10 | cone | 40 | 0.2760948 | 0.5515166 | 0 | 0.3793021 |
| events | 10 | hard | 40 | 0.1494066 | 0.7892333 | 0 | 0.9678731 |
| events | 10 | simplex | 40 | 0.04216561 | 0.1726294 | 0 | 2.290683 |
| events | 14 | cone | 30 | 0.3345585 | 0.5010377 | 0 | 0.5072591 |
| events | 14 | hard | 30 | 0.1676465 | 0.7898505 | 0 | 1.266697 |
| events | 14 | simplex | 30 | 0.09478337 | 0.2010573 | 0 | 3.018942 |
| events | 20 | PCA | 5 | 0.4178311 | 0.6821126 | 0 | 0.1576013 |
| events | 20 | cone | 40 | 0.4026327 | 0.4751912 | 0 | 0.6255533 |
| events | 20 | hard | 40 | 0.1897439 | 0.7633196 | 0 | 1.42233 |
| events | 20 | simplex | 40 | 0.1457475 | 0.2205334 | 0 | 3.694037 |
| events | 32 | PCA | 5 | 0.5126672 | 0.5880315 | 0 | 0.1473552 |
| events | 32 | cone | 40 | 0.4944036 | 0.4241449 | 0 | 0.8953869 |
| events | 32 | hard | 40 | 0.215277 | 0.7532344 | 0 | 1.96254 |
| events | 32 | simplex | 40 | 0.203706 | 0.251362 | 0 | 5.199691 |
| isear | 2 | cone | 30 | 0.0638583 | 0.7176139 | 0 | 0.3244038 |
| isear | 2 | hard | 30 | 0.03077847 | 0.9213385 | 0 | 0.9394286 |
| isear | 2 | simplex | 30 | -0.1916919 | 0.06942876 | 0 | 2.028187 |
| isear | 3 | PCA | 5 | 0.1251005 | 0.9691285 | 0 | 0.1573272 |
| isear | 3 | cone | 40 | 0.09978406 | 0.8468478 | 0 | 0.3541805 |
| isear | 3 | hard | 40 | 0.05869642 | 0.8553347 | 0 | 0.9859759 |
| isear | 3 | simplex | 40 | -0.1420418 | 0.1077397 | 0 | 2.311604 |
| isear | 4 | cone | 30 | 0.1277222 | 0.7309641 | 0 | 0.3706085 |
| isear | 4 | hard | 30 | 0.07616895 | 0.8530146 | 0 | 1.122628 |
| isear | 4 | simplex | 30 | -0.0998458 | 0.1325498 | 0 | 2.324404 |
| isear | 6 | PCA | 5 | 0.2029719 | 0.8904989 | 0 | 0.1705477 |
| isear | 6 | cone | 40 | 0.1795532 | 0.6279368 | 0 | 0.4460868 |
| isear | 6 | hard | 40 | 0.1025621 | 0.8379602 | 0 | 1.117939 |
| isear | 6 | simplex | 40 | -0.03977905 | 0.1392872 | 0 | 2.690634 |
| isear | 8 | cone | 30 | 0.2247838 | 0.6111093 | 0 | 0.479971 |
| isear | 8 | hard | 30 | 0.118828 | 0.8324247 | 0 | 1.162754 |
| isear | 8 | simplex | 30 | 0.004301386 | 0.1750394 | 0 | 2.942701 |
| isear | 10 | PCA | 5 | 0.2790073 | 0.8276327 | 0 | 0.1635972 |
| isear | 10 | cone | 40 | 0.2603999 | 0.5746105 | 0 | 0.5387834 |
| isear | 10 | hard | 40 | 0.1315918 | 0.8404822 | 0 | 1.272371 |
| isear | 10 | simplex | 40 | 0.03663668 | 0.1783192 | 0 | 3.192223 |
| isear | 14 | cone | 30 | 0.3189161 | 0.5140839 | 0 | 0.6001654 |
| isear | 14 | hard | 30 | 0.1556866 | 0.7861977 | 0 | 1.484654 |
| isear | 14 | simplex | 30 | 0.07841518 | 0.1959471 | 0 | 3.575575 |
| isear | 20 | PCA | 5 | 0.4031418 | 0.6846191 | 0 | 0.1682517 |
| isear | 20 | cone | 40 | 0.3871094 | 0.4767716 | 0 | 0.7529946 |
| isear | 20 | hard | 40 | 0.1835231 | 0.7926787 | 0 | 1.760018 |
| isear | 20 | simplex | 40 | 0.1304689 | 0.2132182 | 0 | 4.311593 |
| isear | 32 | PCA | 5 | 0.5051656 | 0.5934449 | 0 | 0.1785368 |
| isear | 32 | cone | 40 | 0.48467 | 0.420714 | 0 | 1.036548 |
| isear | 32 | hard | 40 | 0.209635 | 0.7326563 | 0.025 | 2.459253 |
| isear | 32 | simplex | 40 | 0.1890903 | 0.2463921 | 0 | 6.160705 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** These are held-vector diagnostics. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-shapes.json](../../../docs/exchange/r42/dec19c/block-175/results/TP225-shapes.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-175/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
