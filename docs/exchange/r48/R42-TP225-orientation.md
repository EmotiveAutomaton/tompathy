# R42-TP225-orientation · Do sparse rotations recover directions when only the shared space looks stable?

**1. Question and prediction.** Do sparse rotations recover directions when only the shared space looks stable? Preserve reconstruction exactly. Compare PCA, independent random rotations and varimax on disjoint halves.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2160 varimax fits using masked layer 4 content mean. Elapsed 90.838 seconds.

**3. Registered quantities.**

| archive | width | development R2 | overlap | PCA match | random match | varimax match | mean weakest | at iteration limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | 0.1730217 | 0.9380506 | 0.9671971 | 0.8745032 | 0.9012393 | 0.8772322 | 2 |
| events | 3 | 0.2237059 | 0.7638059 | 0.9446523 | 0.7292336 | 0.6055793 | 0.5306551 | 11 |
| events | 4 | 0.2688436 | 0.944655 | 0.8711021 | 0.7557863 | 0.8276691 | 0.7146281 | 21 |
| events | 6 | 0.3369096 | 0.9127804 | 0.8619612 | 0.6478078 | 0.7123632 | 0.4302443 | 41 |
| events | 8 | 0.3863166 | 0.9471649 | 0.8370852 | 0.6369181 | 0.9033332 | 0.6508535 | 23 |
| events | 10 | 0.4257267 | 0.8697155 | 0.8049277 | 0.548951 | 0.8216511 | 0.3528653 | 14 |
| events | 14 | 0.4937233 | 0.8978736 | 0.747276 | 0.5063845 | 0.6969338 | 0.3504666 | 57 |
| events | 20 | 0.5641917 | 0.8944967 | 0.6896507 | 0.4466456 | 0.7354112 | 0.2594774 | 49 |
| events | 32 | 0.6599631 | 0.8773004 | 0.6104196 | 0.3758183 | 0.744004 | 0.1781838 | 52 |
| isear | 2 | 0.1635372 | 0.9382275 | 0.9660998 | 0.8754444 | 0.9634582 | 0.9539359 | 0 |
| isear | 3 | 0.2116862 | 0.9570098 | 0.9485188 | 0.8047816 | 0.8898631 | 0.8816831 | 1 |
| isear | 4 | 0.2643436 | 0.9672494 | 0.9484201 | 0.7551544 | 0.9819515 | 0.9752954 | 0 |
| isear | 6 | 0.3213402 | 0.873745 | 0.9332508 | 0.6500963 | 0.9129302 | 0.523432 | 0 |
| isear | 8 | 0.381335 | 0.9520736 | 0.9202803 | 0.6152677 | 0.9566043 | 0.9139267 | 4 |
| isear | 10 | 0.4375996 | 0.8788525 | 0.8977422 | 0.5435277 | 0.8715452 | 0.3987937 | 18 |
| isear | 14 | 0.4960293 | 0.90665 | 0.833024 | 0.5016936 | 0.7834593 | 0.3115666 | 25 |
| isear | 20 | 0.5690786 | 0.9009737 | 0.7315374 | 0.4479194 | 0.8415161 | 0.1694036 | 46 |
| isear | 32 | 0.6625135 | 0.8803113 | 0.6194914 | 0.3727521 | 0.7294208 | 0.114196 | 50 |

**4. Verdict.** **Description.** Overlap measures the shared space independently of direction. Matches summarize absolute cosines after pairing.

**5. Limit.** Each width shares its observations and reconstruction with every rotation. Counts at the iteration limit are disclosed. No named directions or outer scores. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-orientation.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-orientation.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_orientation.py](../../../scripts/w39_dec19c_orientation.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
