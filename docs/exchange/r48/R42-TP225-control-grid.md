# R42-TP225-control-grid · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 1970 development fits with each outer fold sealed. Elapsed 3494.768 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | cone | 30 | 0.1284608 | 0.8903615 | 0 | 0.3396509 |
| events | 2 | hard | 30 | 0.08002681 | 0.9906422 | 0.03333333 | 0.9461978 |
| events | 2 | simplex | 30 | -0.2246592 | 0.06301035 | 0 | 2.203877 |
| events | 3 | PCA | 5 | 0.2237034 | 0.9494693 | 0 | 0.1781758 |
| events | 3 | cone | 40 | 0.1805817 | 0.7268925 | 0 | 0.3741113 |
| events | 3 | hard | 40 | 0.1106413 | 0.8162179 | 0.025 | 1.008233 |
| events | 3 | simplex | 40 | -0.1519677 | 0.1382371 | 0 | 2.376542 |
| events | 4 | cone | 30 | 0.2272311 | 0.7170266 | 0 | 0.3588046 |
| events | 4 | hard | 30 | 0.1402423 | 0.8425041 | 0 | 0.9278946 |
| events | 4 | simplex | 30 | -0.0672435 | 0.1376708 | 0 | 2.351499 |
| events | 6 | PCA | 5 | 0.3367509 | 0.8721312 | 0 | 0.1694816 |
| events | 6 | cone | 40 | 0.3059478 | 0.6709406 | 0 | 0.4286447 |
| events | 6 | hard | 40 | 0.1793883 | 0.9069192 | 0 | 1.07673 |
| events | 6 | simplex | 40 | 0.0215454 | 0.1873478 | 0 | 2.685646 |
| events | 8 | cone | 30 | 0.3622352 | 0.61326 | 0 | 0.4762514 |
| events | 8 | hard | 30 | 0.2001328 | 0.8567013 | 0 | 1.130547 |
| events | 8 | simplex | 30 | 0.08227738 | 0.2233662 | 0 | 2.820204 |
| events | 10 | PCA | 5 | 0.4256655 | 0.8120214 | 0 | 0.16424 |
| events | 10 | cone | 40 | 0.4042429 | 0.5802789 | 0 | 0.533947 |
| events | 10 | hard | 40 | 0.2137291 | 0.8264162 | 0 | 1.27944 |
| events | 10 | simplex | 40 | 0.120616 | 0.235874 | 0 | 3.105657 |
| events | 14 | cone | 30 | 0.4750162 | 0.5229488 | 0 | 0.5341675 |
| events | 14 | hard | 30 | 0.2347153 | 0.7906744 | 0.06666667 | 1.410683 |
| events | 14 | simplex | 30 | 0.1782213 | 0.2610076 | 0 | 3.263675 |
| events | 20 | PCA | 5 | 0.563951 | 0.6969231 | 0 | 0.1579338 |
| events | 20 | cone | 40 | 0.5476256 | 0.4814079 | 0 | 0.6813564 |
| events | 20 | hard | 40 | 0.2552308 | 0.7634186 | 0.15 | 1.657013 |
| events | 20 | simplex | 40 | 0.2337701 | 0.2930464 | 0 | 3.966281 |
| events | 32 | PCA | 5 | 0.6599627 | 0.6185692 | 0 | 0.1597208 |
| events | 32 | cone | 40 | 0.640366 | 0.4430385 | 0 | 0.9252633 |
| events | 32 | hard | 40 | 0.2802275 | 0.7474418 | 0.35 | 2.262547 |
| events | 32 | simplex | 40 | 0.2938943 | 0.3288458 | 0 | 5.382838 |
| isear | 2 | cone | 30 | 0.1268834 | 0.9027116 | 0 | 0.3463428 |
| isear | 2 | hard | 30 | 0.07608055 | 0.9883918 | 0 | 0.9256173 |
| isear | 2 | simplex | 30 | -0.2124659 | 0.09628538 | 0 | 2.335338 |
| isear | 3 | PCA | 5 | 0.2108947 | 0.9303237 | 0 | 0.167076 |
| isear | 3 | cone | 40 | 0.1781577 | 0.7067914 | 0 | 0.4161123 |
| isear | 3 | hard | 40 | 0.1038197 | 0.8077009 | 0 | 1.052296 |
| isear | 3 | simplex | 40 | -0.132584 | 0.1359792 | 0 | 2.64281 |
| isear | 4 | cone | 30 | 0.2253371 | 0.685498 | 0 | 0.4354467 |
| isear | 4 | hard | 30 | 0.1220647 | 0.8074211 | 0 | 1.047942 |
| isear | 4 | simplex | 30 | -0.06186879 | 0.166213 | 0 | 2.705016 |
| isear | 6 | PCA | 5 | 0.3212294 | 0.9284335 | 0 | 0.1791168 |
| isear | 6 | cone | 40 | 0.2969799 | 0.6615621 | 0 | 0.4808007 |
| isear | 6 | hard | 40 | 0.1625919 | 0.8529276 | 0 | 1.200596 |
| isear | 6 | simplex | 40 | 0.01054166 | 0.1892067 | 0 | 2.880067 |
| isear | 8 | cone | 30 | 0.3522406 | 0.5890712 | 0 | 0.4833804 |
| isear | 8 | hard | 30 | 0.1885857 | 0.8222503 | 0 | 1.255018 |
| isear | 8 | simplex | 30 | 0.06898976 | 0.2280692 | 0 | 2.934964 |
| isear | 10 | PCA | 5 | 0.4387059 | 0.9038529 | 0 | 0.1745386 |
| isear | 10 | cone | 40 | 0.4085962 | 0.5862987 | 0 | 0.5906006 |
| isear | 10 | hard | 40 | 0.2116119 | 0.8248032 | 0 | 1.445789 |
| isear | 10 | simplex | 40 | 0.1118161 | 0.2444021 | 0 | 3.505651 |
| isear | 14 | cone | 30 | 0.4842087 | 0.5268036 | 0 | 0.6641357 |
| isear | 14 | hard | 30 | 0.2508913 | 0.8123853 | 0.03333333 | 1.639853 |
| isear | 14 | simplex | 30 | 0.1565978 | 0.2511458 | 0 | 3.871578 |
| isear | 20 | PCA | 5 | 0.5700556 | 0.7989455 | 0 | 0.1657007 |
| isear | 20 | cone | 40 | 0.554528 | 0.4923384 | 0 | 0.7894505 |
| isear | 20 | hard | 40 | 0.2821989 | 0.7837462 | 0.075 | 1.79001 |
| isear | 20 | simplex | 40 | 0.2158819 | 0.287032 | 0 | 4.404864 |
| isear | 32 | PCA | 5 | 0.6630659 | 0.6534537 | 0 | 0.173518 |
| isear | 32 | cone | 40 | 0.6483666 | 0.4401424 | 0 | 1.09515 |
| isear | 32 | hard | 40 | 0.3173027 | 0.763098 | 0.1 | 2.552482 |
| isear | 32 | simplex | 40 | 0.2775102 | 0.3282486 | 0 | 6.513256 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** Length-control, layer four, content mean. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-control-grid.json](../../../docs/exchange/r42/dec19c/block-192/results/TP225-control-grid.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-192/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
