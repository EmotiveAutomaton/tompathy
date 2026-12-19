# R42-TP225-blind · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 280 development fits with each outer fold sealed. Elapsed 334.680 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1179051 | 0.9691251 | 0 | 0.1314396 |
| events | 2 | cone | 10 | 0.09050559 | 0.8076429 | 0 | 0.2345788 |
| events | 2 | hard | 10 | 0.06618677 | 0.9914931 | 0 | 0.6450122 |
| events | 2 | simplex | 10 | -0.2186321 | 0.08912072 | 0 | 1.521509 |
| events | 4 | PCA | 5 | 0.1750596 | 0.8376082 | 0 | 0.1258053 |
| events | 4 | cone | 10 | 0.151391 | 0.72828 | 0 | 0.2628396 |
| events | 4 | hard | 10 | 0.1026536 | 0.841644 | 0 | 0.7348876 |
| events | 4 | simplex | 10 | -0.1046306 | 0.1178915 | 0 | 1.690926 |
| events | 8 | PCA | 5 | 0.2611177 | 0.823978 | 0 | 0.1414841 |
| events | 8 | cone | 10 | 0.23969 | 0.6028026 | 0 | 0.3857256 |
| events | 8 | hard | 10 | 0.137694 | 0.789373 | 0 | 0.9048296 |
| events | 8 | simplex | 10 | 0.01394306 | 0.1876159 | 0 | 2.339407 |
| events | 14 | PCA | 5 | 0.3517106 | 0.7407882 | 0 | 0.1556336 |
| events | 14 | cone | 10 | 0.3350436 | 0.5046609 | 0 | 0.5501774 |
| events | 14 | hard | 10 | 0.1693697 | 0.7364676 | 0 | 1.250939 |
| events | 14 | simplex | 10 | 0.09519451 | 0.1750086 | 0 | 3.11109 |
| isear | 2 | PCA | 5 | 0.09320868 | 0.9754797 | 0 | 0.1672436 |
| isear | 2 | cone | 10 | 0.06486403 | 0.553812 | 0 | 0.3466439 |
| isear | 2 | hard | 10 | 0.03069069 | 0.8294532 | 0 | 1.035616 |
| isear | 2 | simplex | 10 | -0.1903819 | 0.0613277 | 0 | 2.182767 |
| isear | 4 | PCA | 5 | 0.1554777 | 0.9632286 | 0 | 0.1669687 |
| isear | 4 | cone | 10 | 0.1281832 | 0.7449719 | 0 | 0.4048088 |
| isear | 4 | hard | 10 | 0.07616006 | 0.863686 | 0 | 1.079918 |
| isear | 4 | simplex | 10 | -0.09324927 | 0.1374951 | 0 | 2.438176 |
| isear | 8 | PCA | 5 | 0.2460008 | 0.8808387 | 0 | 0.1609896 |
| isear | 8 | cone | 10 | 0.2246213 | 0.6318532 | 0 | 0.4672452 |
| isear | 8 | hard | 10 | 0.1175038 | 0.8580208 | 0 | 1.10765 |
| isear | 8 | simplex | 10 | 0.006853216 | 0.1531654 | 0 | 2.823102 |
| isear | 14 | PCA | 5 | 0.3360527 | 0.7513893 | 0 | 0.1733777 |
| isear | 14 | cone | 10 | 0.3177782 | 0.5137056 | 0 | 0.6600329 |
| isear | 14 | hard | 10 | 0.1602919 | 0.8052566 | 0 | 1.530865 |
| isear | 14 | simplex | 10 | 0.0875828 | 0.2011369 | 0 | 3.817949 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** These are held-vector diagnostics. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-blind.json](../../../docs/exchange/r42/dec19c/block-171/results/TP225-blind.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-171/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
