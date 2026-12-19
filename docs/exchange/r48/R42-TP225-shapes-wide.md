# R42-TP225-shapes-wide · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 500 development fits with each outer fold sealed. Elapsed 2523.968 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 48 | PCA | 5 | 0.5983727 | 0.5018221 | 0 | 0.1729944 |
| events | 48 | cone | 40 | 0.5763729 | 0.3898836 | 0 | 1.428353 |
| events | 48 | hard | 40 | 0.2345661 | 0.6982698 | 0.1 | 3.080802 |
| events | 48 | simplex | 40 | 0.251202 | 0.2727792 | 0 | 7.996505 |
| events | 64 | PCA | 5 | 0.6627376 | 0.4449668 | 0 | 0.1718271 |
| events | 64 | cone | 40 | 0.6365053 | 0.3732373 | 0 | 2.690214 |
| events | 64 | hard | 40 | 0.2470146 | 0.647067 | 0.5 | 3.565518 |
| events | 64 | simplex | 40 | 0.2860355 | 0.2917327 | 0 | 11.45858 |
| isear | 48 | PCA | 5 | 0.5948556 | 0.5162986 | 0 | 0.1980079 |
| isear | 48 | cone | 40 | 0.5705214 | 0.3852815 | 0 | 1.509628 |
| isear | 48 | hard | 40 | 0.228339 | 0.6841911 | 0.2 | 3.241644 |
| isear | 48 | simplex | 40 | 0.2401272 | 0.2709834 | 0 | 8.375323 |
| isear | 64 | PCA | 5 | 0.6590414 | 0.4500063 | 0 | 0.1820728 |
| isear | 64 | cone | 40 | 0.6318789 | 0.3625509 | 0 | 2.834884 |
| isear | 64 | hard | 40 | 0.2404026 | 0.6479243 | 0.3 | 3.786281 |
| isear | 64 | simplex | 40 | 0.2702853 | 0.28449 | 0 | 11.79612 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** These are held-vector diagnostics. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-shapes-wide.json](../../../docs/exchange/r42/dec19c/block-195/results/TP225-shapes-wide.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-195/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [BOUNDARY.md](../../../docs/exchange/r42/dec19c/BOUNDARY.md) · [Report builder](../../../scripts/r48_reports.py)
