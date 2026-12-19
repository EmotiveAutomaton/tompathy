# R42-TP225-mask-grid · Does a small dictionary reconstruct events from new writer groups?

**1. Question and prediction.** Does a small dictionary reconstruct events from new writer groups? Compare reconstruction with the training mean and match directions across disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 6,600 and 7,666 reports. 1970 development fits with each outer fold sealed. Elapsed 3727.792 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | cone | 30 | 0.128716 | 0.8938252 | 0 | 0.3706352 |
| events | 2 | hard | 30 | 0.07996107 | 0.9905174 | 0.03333333 | 0.9958907 |
| events | 2 | simplex | 30 | -0.224873 | 0.06320494 | 0 | 2.314887 |
| events | 3 | PCA | 5 | 0.2237059 | 0.9446523 | 0 | 0.1860993 |
| events | 3 | cone | 40 | 0.1805825 | 0.7201744 | 0 | 0.4607816 |
| events | 3 | hard | 40 | 0.1105752 | 0.8095999 | 0.025 | 1.13163 |
| events | 3 | simplex | 40 | -0.152134 | 0.1377708 | 0 | 2.690716 |
| events | 4 | cone | 30 | 0.2275983 | 0.716768 | 0 | 0.4197598 |
| events | 4 | hard | 30 | 0.1395034 | 0.8377915 | 0 | 1.014162 |
| events | 4 | simplex | 30 | -0.06823487 | 0.1363377 | 0 | 2.613294 |
| events | 6 | PCA | 5 | 0.3369095 | 0.8619612 | 0 | 0.1850594 |
| events | 6 | cone | 40 | 0.3061027 | 0.673123 | 0 | 0.4987846 |
| events | 6 | hard | 40 | 0.1795375 | 0.9109178 | 0 | 1.258934 |
| events | 6 | simplex | 40 | 0.02142761 | 0.1863987 | 0 | 2.943187 |
| events | 8 | cone | 30 | 0.3624436 | 0.6234289 | 0 | 0.5241676 |
| events | 8 | hard | 30 | 0.2003735 | 0.8488158 | 0 | 1.189656 |
| events | 8 | simplex | 30 | 0.08208623 | 0.2243122 | 0 | 3.134653 |
| events | 10 | PCA | 5 | 0.4257267 | 0.8049277 | 0 | 0.1671289 |
| events | 10 | cone | 40 | 0.4043666 | 0.579543 | 0 | 0.5113008 |
| events | 10 | hard | 40 | 0.2137661 | 0.8270416 | 0 | 1.271729 |
| events | 10 | simplex | 40 | 0.120578 | 0.2365984 | 0 | 3.106077 |
| events | 14 | cone | 30 | 0.4750278 | 0.5252137 | 0 | 0.6242338 |
| events | 14 | hard | 30 | 0.2352551 | 0.8026767 | 0.06666667 | 1.567944 |
| events | 14 | simplex | 30 | 0.1785077 | 0.2591882 | 0 | 3.578961 |
| events | 20 | PCA | 5 | 0.5641917 | 0.6896507 | 0 | 0.1758121 |
| events | 20 | cone | 40 | 0.5475099 | 0.4855197 | 0 | 0.786973 |
| events | 20 | hard | 40 | 0.2550873 | 0.7625871 | 0.075 | 1.740697 |
| events | 20 | simplex | 40 | 0.2342847 | 0.2936729 | 0 | 4.424604 |
| events | 32 | PCA | 5 | 0.6599631 | 0.6104196 | 0 | 0.1927919 |
| events | 32 | cone | 40 | 0.6402638 | 0.441653 | 0 | 1.028001 |
| events | 32 | hard | 40 | 0.28018 | 0.7439516 | 0.4 | 2.315375 |
| events | 32 | simplex | 40 | 0.2940004 | 0.3295811 | 0 | 6.038509 |
| isear | 2 | cone | 30 | 0.1270466 | 0.9045719 | 0 | 0.4426419 |
| isear | 2 | hard | 30 | 0.07614105 | 0.9883816 | 0 | 1.13854 |
| isear | 2 | simplex | 30 | -0.2127147 | 0.1006775 | 0 | 2.710619 |
| isear | 3 | PCA | 5 | 0.2116863 | 0.9485188 | 0 | 0.1789399 |
| isear | 3 | cone | 40 | 0.1782208 | 0.7322962 | 0 | 0.4189335 |
| isear | 3 | hard | 40 | 0.1046021 | 0.8550016 | 0 | 1.150597 |
| isear | 3 | simplex | 40 | -0.1334069 | 0.1433453 | 0 | 2.59311 |
| isear | 4 | cone | 30 | 0.2262618 | 0.7072407 | 0 | 0.40738 |
| isear | 4 | hard | 30 | 0.123756 | 0.8240615 | 0 | 1.067577 |
| isear | 4 | simplex | 30 | -0.06194587 | 0.1624223 | 0 | 2.576046 |
| isear | 6 | PCA | 5 | 0.3213402 | 0.9332508 | 0 | 0.178572 |
| isear | 6 | cone | 40 | 0.2981748 | 0.6512015 | 0 | 0.4963541 |
| isear | 6 | hard | 40 | 0.1635346 | 0.8499926 | 0 | 1.280107 |
| isear | 6 | simplex | 40 | 0.01133217 | 0.1844974 | 0 | 2.960628 |
| isear | 8 | cone | 30 | 0.3525749 | 0.5863501 | 0 | 0.5252196 |
| isear | 8 | hard | 30 | 0.1901661 | 0.8316567 | 0.03333333 | 1.287171 |
| isear | 8 | simplex | 30 | 0.06914021 | 0.2254274 | 0 | 3.207495 |
| isear | 10 | PCA | 5 | 0.4375996 | 0.8977422 | 0 | 0.1808371 |
| isear | 10 | cone | 40 | 0.4110821 | 0.5853459 | 0 | 0.57508 |
| isear | 10 | hard | 40 | 0.212029 | 0.8353891 | 0 | 1.458538 |
| isear | 10 | simplex | 40 | 0.1113623 | 0.2524457 | 0 | 3.510353 |
| isear | 14 | cone | 30 | 0.4828956 | 0.5290517 | 0 | 0.7000161 |
| isear | 14 | hard | 30 | 0.252044 | 0.804087 | 0.03333333 | 1.671557 |
| isear | 14 | simplex | 30 | 0.1567457 | 0.2489571 | 0 | 4.045999 |
| isear | 20 | PCA | 5 | 0.5690786 | 0.7315374 | 0 | 0.1877328 |
| isear | 20 | cone | 40 | 0.5538402 | 0.4840327 | 0 | 0.851242 |
| isear | 20 | hard | 40 | 0.2852851 | 0.7859332 | 0.075 | 1.94419 |
| isear | 20 | simplex | 40 | 0.2155035 | 0.2864526 | 0 | 4.906201 |
| isear | 32 | PCA | 5 | 0.6625135 | 0.6194914 | 0 | 0.2105544 |
| isear | 32 | cone | 40 | 0.6475433 | 0.4394463 | 0 | 1.136782 |
| isear | 32 | hard | 40 | 0.3129709 | 0.7653835 | 0.15 | 2.607596 |
| isear | 32 | simplex | 40 | 0.277204 | 0.3277154 | 0 | 6.65174 |

**4. Verdict.** **Description.** Development reconstruction and direction matching are recorded separately. No dictionary has been selected.

**5. Limit.** Masked, layer four, content mean. One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-mask-grid.json](../../../docs/exchange/r42/dec19c/block-186/results/TP225-mask-grid.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-186/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
