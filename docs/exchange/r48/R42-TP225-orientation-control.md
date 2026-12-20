# R42-TP225-orientation-control · Do sparse rotations recover directions when only the shared space looks stable?

**1. Question and prediction.** Do sparse rotations recover directions when only the shared space looks stable? Preserve reconstruction exactly. Compare PCA, independent random rotations and varimax on disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2160 varimax fits using length-control layer 4 content mean. Elapsed 91.685 seconds.

**3. Registered quantities.**

| archive | width | development R2 | overlap | PCA match | random match | varimax match | mean weakest | at iteration limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | 0.1729924 | 0.9425345 | 0.9696179 | 0.8767516 | 0.8900025 | 0.8685332 | 2 |
| events | 3 | 0.2237034 | 0.7642172 | 0.9494692 | 0.7263338 | 0.5969309 | 0.5233501 | 17 |
| events | 4 | 0.2687446 | 0.9445458 | 0.8725055 | 0.7549863 | 0.8281851 | 0.7052465 | 26 |
| events | 6 | 0.3367509 | 0.9196422 | 0.8721312 | 0.6500323 | 0.74343 | 0.5636579 | 39 |
| events | 8 | 0.3861949 | 0.9466734 | 0.8489881 | 0.6352985 | 0.905641 | 0.6712525 | 13 |
| events | 10 | 0.4256655 | 0.8716805 | 0.8120214 | 0.5483926 | 0.8344094 | 0.3810539 | 12 |
| events | 14 | 0.4936066 | 0.8957802 | 0.7475908 | 0.4992075 | 0.7154336 | 0.288324 | 54 |
| events | 20 | 0.563951 | 0.8920353 | 0.6969231 | 0.4403778 | 0.7318896 | 0.2644213 | 42 |
| events | 32 | 0.6599627 | 0.8777942 | 0.6185692 | 0.3754512 | 0.7541121 | 0.1895799 | 47 |
| isear | 2 | 0.1630376 | 0.9220083 | 0.9571823 | 0.8667768 | 0.9525477 | 0.9374099 | 0 |
| isear | 3 | 0.2108947 | 0.9146279 | 0.9303237 | 0.785871 | 0.8552504 | 0.807147 | 4 |
| isear | 4 | 0.2596661 | 0.9665492 | 0.9032738 | 0.7471783 | 0.9813019 | 0.974397 | 0 |
| isear | 6 | 0.3212294 | 0.9441433 | 0.9284334 | 0.6699893 | 0.9568565 | 0.8753193 | 4 |
| isear | 8 | 0.381271 | 0.9511002 | 0.9290455 | 0.6231061 | 0.9524261 | 0.7331679 | 5 |
| isear | 10 | 0.4387059 | 0.8995749 | 0.9038529 | 0.5630475 | 0.8260172 | 0.4104684 | 20 |
| isear | 14 | 0.498132 | 0.9283386 | 0.8574622 | 0.5156285 | 0.8427969 | 0.3757858 | 33 |
| isear | 20 | 0.5700556 | 0.9050784 | 0.7989456 | 0.447561 | 0.849398 | 0.2515807 | 20 |
| isear | 32 | 0.6630659 | 0.8828395 | 0.6534536 | 0.3731293 | 0.7539463 | 0.1577332 | 42 |

**4. Verdict.** **Description.** Overlap measures the shared space independently of direction. Matches summarize absolute cosines after pairing.

**5. Limit.** Each width shares its observations and reconstruction with every rotation. Counts at the iteration limit are disclosed. No named directions or outer scores. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-orientation-control.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-orientation-control.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_orientation.py](../../../scripts/w39_dec19c_orientation.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
