# R42-TP225-control · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 280 development fits with each outer fold sealed. Elapsed 343.028 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 5 | 0.1729924 | 0.969618 | 0 | 0.1509337 |
| events | 2 | cone | 10 | 0.1309475 | 0.7085452 | 0 | 0.2833598 |
| events | 2 | hard | 10 | 0.08273956 | 0.9907385 | 0 | 0.8100186 |
| events | 2 | simplex | 10 | -0.2233274 | 0.07702927 | 0 | 1.841337 |
| events | 4 | PCA | 5 | 0.2687446 | 0.8725055 | 0 | 0.1428771 |
| events | 4 | cone | 10 | 0.2273869 | 0.7154597 | 0 | 0.2856459 |
| events | 4 | hard | 10 | 0.1317538 | 0.8691276 | 0 | 0.823818 |
| events | 4 | simplex | 10 | -0.07446765 | 0.1957569 | 0 | 1.911436 |
| events | 8 | PCA | 5 | 0.386195 | 0.8489881 | 0 | 0.1603966 |
| events | 8 | cone | 10 | 0.3624496 | 0.6140985 | 0 | 0.3900512 |
| events | 8 | hard | 10 | 0.2008189 | 0.8959443 | 0 | 1.036735 |
| events | 8 | simplex | 10 | 0.08234911 | 0.2548615 | 0 | 2.499415 |
| events | 14 | PCA | 5 | 0.4936066 | 0.7475908 | 0 | 0.155754 |
| events | 14 | cone | 10 | 0.4766177 | 0.5268834 | 0 | 0.5553258 |
| events | 14 | hard | 10 | 0.2349662 | 0.788675 | 0 | 1.343369 |
| events | 14 | simplex | 10 | 0.1776298 | 0.2576552 | 0 | 3.235611 |
| isear | 2 | PCA | 5 | 0.1630376 | 0.9571823 | 0 | 0.1734967 |
| isear | 2 | cone | 10 | 0.1278776 | 0.925057 | 0 | 0.3634196 |
| isear | 2 | hard | 10 | 0.076043 | 0.9883913 | 0 | 0.9163505 |
| isear | 2 | simplex | 10 | -0.214721 | 0.1009311 | 0 | 2.254999 |
| isear | 4 | PCA | 5 | 0.2596661 | 0.9032739 | 0 | 0.1498543 |
| isear | 4 | cone | 10 | 0.2266542 | 0.6822187 | 0 | 0.3318576 |
| isear | 4 | hard | 10 | 0.12489 | 0.8284727 | 0 | 0.9205343 |
| isear | 4 | simplex | 10 | -0.06875241 | 0.1671664 | 0 | 2.244292 |
| isear | 8 | PCA | 5 | 0.381271 | 0.9290455 | 0 | 0.1493935 |
| isear | 8 | cone | 10 | 0.3588205 | 0.6349362 | 0 | 0.4155694 |
| isear | 8 | hard | 10 | 0.1912906 | 0.823265 | 0 | 1.1123 |
| isear | 8 | simplex | 10 | 0.06771235 | 0.2076751 | 0 | 2.664551 |
| isear | 14 | PCA | 5 | 0.498132 | 0.8574622 | 0 | 0.1639942 |
| isear | 14 | cone | 10 | 0.4842124 | 0.546011 | 0 | 0.5712856 |
| isear | 14 | hard | 10 | 0.2492996 | 0.7962251 | 0 | 1.485438 |
| isear | 14 | simplex | 10 | 0.1781854 | 0.2691022 | 0 | 3.423106 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** Length-control, layer four, content mean. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-control.json](../../../docs/exchange/r42/dec19c/block-182/results/TP225-control.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-182/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
