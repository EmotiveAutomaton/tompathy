# R42-TP225-masked · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 280 development fits with each outer fold sealed. Elapsed 372.422 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1730217 | 0.9671971 | 0 | 0.1784519 |
| events | 2 | cone | 10 | 0.1305564 | 0.8118965 | 0 | 0.3645476 |
| events | 2 | hard | 10 | 0.08267267 | 0.9906499 | 0 | 0.9651202 |
| events | 2 | simplex | 10 | -0.2245545 | 0.07667823 | 0 | 2.263192 |
| events | 4 | PCA | 5 | 0.2688436 | 0.8711021 | 0 | 0.1734436 |
| events | 4 | cone | 10 | 0.227292 | 0.7152278 | 0 | 0.3580113 |
| events | 4 | hard | 10 | 0.1319091 | 0.8687426 | 0 | 0.9929339 |
| events | 4 | simplex | 10 | -0.07470279 | 0.1904489 | 0 | 2.282697 |
| events | 8 | PCA | 5 | 0.3863166 | 0.8370852 | 0 | 0.1635275 |
| events | 8 | cone | 10 | 0.3626288 | 0.6208059 | 0 | 0.4130338 |
| events | 8 | hard | 10 | 0.2006332 | 0.8948903 | 0 | 1.097285 |
| events | 8 | simplex | 10 | 0.08218891 | 0.2542257 | 0 | 2.609397 |
| events | 14 | PCA | 5 | 0.4937233 | 0.747276 | 0 | 0.1700044 |
| events | 14 | cone | 10 | 0.4764777 | 0.5311743 | 0 | 0.564593 |
| events | 14 | hard | 10 | 0.2346177 | 0.7919294 | 0 | 1.475166 |
| events | 14 | simplex | 10 | 0.1770823 | 0.2566318 | 0 | 3.414613 |
| isear | 2 | PCA | 5 | 0.1635372 | 0.9660998 | 0 | 0.1756973 |
| isear | 2 | cone | 10 | 0.1261906 | 0.921264 | 0 | 0.3799447 |
| isear | 2 | hard | 10 | 0.07613132 | 0.9885005 | 0 | 1.022556 |
| isear | 2 | simplex | 10 | -0.2140309 | 0.0974229 | 0 | 2.352816 |
| isear | 4 | PCA | 5 | 0.2643436 | 0.9484201 | 0 | 0.1719779 |
| isear | 4 | cone | 10 | 0.2275239 | 0.7046907 | 0 | 0.3709281 |
| isear | 4 | hard | 10 | 0.1254123 | 0.7982924 | 0 | 1.066897 |
| isear | 4 | simplex | 10 | -0.06688536 | 0.164514 | 0 | 2.460376 |
| isear | 8 | PCA | 5 | 0.381335 | 0.9202803 | 0 | 0.161191 |
| isear | 8 | cone | 10 | 0.3567903 | 0.6162218 | 0 | 0.4403227 |
| isear | 8 | hard | 10 | 0.194078 | 0.8805035 | 0 | 1.18268 |
| isear | 8 | simplex | 10 | 0.06675104 | 0.1996155 | 0 | 2.800637 |
| isear | 14 | PCA | 5 | 0.4960293 | 0.833024 | 0 | 0.1581066 |
| isear | 14 | cone | 10 | 0.4831517 | 0.5470766 | 0 | 0.5749108 |
| isear | 14 | hard | 10 | 0.2531772 | 0.7966232 | 0.1 | 1.472707 |
| isear | 14 | simplex | 10 | 0.1776156 | 0.272808 | 0 | 3.496112 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** Masked, layer four, content mean. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-masked.json](../../../docs/exchange/r42/dec19c/block-182/results/TP225-masked.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-182/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
