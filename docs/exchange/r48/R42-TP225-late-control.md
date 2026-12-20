# R42-TP225-late-control · Does development reconstruction survive a change of layer, masking or pooling?

**1. Question and prediction.** Does development reconstruction survive a change of layer, masking or pooling? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2250 fits using length-control layer 5 content mean. Elapsed 2349.656 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1752368 | 0.961489 | 0 | 0.1060572 |
| events | 2 | cone | 40 | 0.1288066 | 0.8142177 | 0 | 0.1712263 |
| events | 2 | hard | 40 | 0.07661231 | 0.9853596 | 0.025 | 0.5683289 |
| events | 2 | simplex | 40 | -0.199102 | 0.06010632 | 0 | 1.183247 |
| events | 3 | PCA | 5 | 0.2269791 | 0.9451201 | 0 | 0.1028721 |
| events | 3 | cone | 40 | 0.189533 | 0.7951287 | 0 | 0.1981595 |
| events | 3 | hard | 40 | 0.1066223 | 0.7645172 | 0.025 | 0.6455797 |
| events | 3 | simplex | 40 | -0.1303541 | 0.1362796 | 0 | 1.323329 |
| events | 4 | PCA | 5 | 0.2657543 | 0.9329619 | 0 | 0.1045719 |
| events | 4 | cone | 40 | 0.2299059 | 0.6816536 | 0 | 0.1881837 |
| events | 4 | hard | 40 | 0.1287927 | 0.8171514 | 0 | 0.585293 |
| events | 4 | simplex | 40 | -0.05469387 | 0.1610876 | 0 | 1.312149 |
| events | 6 | PCA | 5 | 0.3373992 | 0.9155175 | 0 | 0.1052131 |
| events | 6 | cone | 40 | 0.3094824 | 0.6622847 | 0 | 0.229409 |
| events | 6 | hard | 40 | 0.1693165 | 0.8498752 | 0 | 0.7167555 |
| events | 6 | simplex | 40 | 0.02615488 | 0.1976461 | 0 | 1.489863 |
| events | 8 | PCA | 5 | 0.3917028 | 0.8982704 | 0 | 0.1076747 |
| events | 8 | cone | 40 | 0.3652559 | 0.604901 | 0 | 0.2429272 |
| events | 8 | hard | 40 | 0.1956397 | 0.8627455 | 0.025 | 0.7319773 |
| events | 8 | simplex | 40 | 0.08782526 | 0.2326105 | 0 | 1.59404 |
| events | 10 | PCA | 5 | 0.4354287 | 0.8599956 | 0 | 0.1057785 |
| events | 10 | cone | 40 | 0.4123079 | 0.5722577 | 0 | 0.2794543 |
| events | 10 | hard | 40 | 0.2102781 | 0.8454666 | 0 | 0.8570578 |
| events | 10 | simplex | 40 | 0.1264256 | 0.2412219 | 0 | 1.824334 |
| events | 14 | PCA | 5 | 0.5025152 | 0.7412296 | 0 | 0.115129 |
| events | 14 | cone | 40 | 0.4839242 | 0.525043 | 0 | 0.3271164 |
| events | 14 | hard | 40 | 0.231181 | 0.8023901 | 0.05 | 0.9940286 |
| events | 14 | simplex | 40 | 0.1838537 | 0.2663578 | 0 | 2.092747 |
| events | 20 | PCA | 5 | 0.5761156 | 0.6702092 | 0 | 0.1113099 |
| events | 20 | cone | 40 | 0.5593336 | 0.4925529 | 0 | 0.4210954 |
| events | 20 | hard | 40 | 0.2523448 | 0.7679537 | 0.2 | 1.157223 |
| events | 20 | simplex | 40 | 0.2367225 | 0.2993024 | 0 | 2.594616 |
| events | 32 | PCA | 5 | 0.6750555 | 0.6051179 | 0 | 0.1083963 |
| events | 32 | cone | 40 | 0.6555586 | 0.440526 | 0 | 0.6008389 |
| events | 32 | hard | 40 | 0.2800262 | 0.7415304 | 0.45 | 1.614895 |
| events | 32 | simplex | 40 | 0.2964146 | 0.3322053 | 0 | 3.6966 |
| isear | 2 | PCA | 5 | 0.1769619 | 0.9584714 | 0 | 0.1120146 |
| isear | 2 | cone | 40 | 0.1343654 | 0.8006387 | 0 | 0.1733168 |
| isear | 2 | hard | 40 | 0.0629238 | 0.8196181 | 0 | 0.6100541 |
| isear | 2 | simplex | 40 | -0.1849123 | 0.08986046 | 0 | 1.255189 |
| isear | 3 | PCA | 5 | 0.2384679 | 0.9516907 | 0 | 0.1125075 |
| isear | 3 | cone | 40 | 0.1985231 | 0.798077 | 0 | 0.2040568 |
| isear | 3 | hard | 40 | 0.1121493 | 0.9532348 | 0 | 0.6891062 |
| isear | 3 | simplex | 40 | -0.1101872 | 0.1609586 | 0 | 1.39146 |
| isear | 4 | PCA | 5 | 0.291281 | 0.9386242 | 0 | 0.1111474 |
| isear | 4 | cone | 40 | 0.2492661 | 0.7242196 | 0 | 0.1934659 |
| isear | 4 | hard | 40 | 0.1320318 | 0.8575777 | 0 | 0.6327516 |
| isear | 4 | simplex | 40 | -0.04289955 | 0.1912959 | 0 | 1.383797 |
| isear | 6 | PCA | 5 | 0.3465253 | 0.9306542 | 0 | 0.1115059 |
| isear | 6 | cone | 40 | 0.3232428 | 0.6682052 | 0 | 0.2373632 |
| isear | 6 | hard | 40 | 0.1732902 | 0.855385 | 0 | 0.7853545 |
| isear | 6 | simplex | 40 | 0.03052497 | 0.1935193 | 0 | 1.580548 |
| isear | 8 | PCA | 5 | 0.399029 | 0.9093099 | 0 | 0.1116167 |
| isear | 8 | cone | 40 | 0.3752759 | 0.6036295 | 0 | 0.2508795 |
| isear | 8 | hard | 40 | 0.2022362 | 0.82154 | 0 | 0.814341 |
| isear | 8 | simplex | 40 | 0.08630792 | 0.23577 | 0 | 1.704103 |
| isear | 10 | PCA | 5 | 0.4559604 | 0.8480387 | 0 | 0.1109434 |
| isear | 10 | cone | 40 | 0.4269178 | 0.5484481 | 0 | 0.2869048 |
| isear | 10 | hard | 40 | 0.2243944 | 0.8121636 | 0.05 | 0.9540783 |
| isear | 10 | simplex | 40 | 0.1281248 | 0.2542336 | 0 | 1.93565 |
| isear | 14 | PCA | 5 | 0.5211848 | 0.7567627 | 0 | 0.1119124 |
| isear | 14 | cone | 40 | 0.5058044 | 0.5247949 | 0 | 0.3395257 |
| isear | 14 | hard | 40 | 0.2619075 | 0.8185245 | 0 | 1.116687 |
| isear | 14 | simplex | 40 | 0.1772966 | 0.2710391 | 0 | 2.25662 |
| isear | 20 | PCA | 5 | 0.607775 | 0.743612 | 0 | 0.1141508 |
| isear | 20 | cone | 40 | 0.5865273 | 0.4753019 | 0 | 0.4301313 |
| isear | 20 | hard | 40 | 0.2957384 | 0.7593884 | 0.125 | 1.298902 |
| isear | 20 | simplex | 40 | 0.229582 | 0.2957386 | 0 | 2.799295 |
| isear | 32 | PCA | 5 | 0.7015525 | 0.6579027 | 0 | 0.1151384 |
| isear | 32 | cone | 40 | 0.6836093 | 0.4472999 | 0 | 0.6247027 |
| isear | 32 | hard | 40 | 0.3281404 | 0.7367467 | 0.4 | 1.811962 |
| isear | 32 | simplex | 40 | 0.290623 | 0.3344541 | 0 | 4.102002 |

**4. Verdict.** **Description.** Each row summarizes inner validation with outer folds sealed.

**5. Limit.** The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-late-control.json](../../../docs/exchange/r42/dec19c/block-200/results/TP225-late-control.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-200/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
