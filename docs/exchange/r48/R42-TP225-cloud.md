# R42-TP225-cloud · Can smooth data account for apparent agreement between independently rotated axes?

**1. Question and prediction.** Can smooth data account for apparent agreement between independently rotated axes? Compare five-fold mean matches with 40 simulated trajectories at each fixed width.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. Masked. 400 simulated fold panels using only training covariance. Elapsed 3355.534 seconds.

**3. Registered quantities.**

| archive | width | overlap observed | overlap null median | overlap null p95 | overlap null >= observed | PCA observed | PCA null median | PCA null p95 | PCA null >= observed | varimax observed | varimax null median | varimax null p95 | varimax null >= observed | rotations at limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | 0.9380506 | 0.9260083 | 0.9685708 | 16 | 0.9671971 | 0.9594287 | 0.9832928 | 15 | 0.9012393 | 0.8943964 | 0.9549094 | 16 | 244 |
| events | 3 | 0.7638059 | 0.8755592 | 0.927665 | 40 | 0.9446523 | 0.9359471 | 0.9745879 | 16 | 0.6055793 | 0.8382839 | 0.8931667 | 40 | 455 |
| events | 4 | 0.944655 | 0.9672788 | 0.9736242 | 40 | 0.8711021 | 0.9115798 | 0.9416627 | 38 | 0.8276691 | 0.8921115 | 0.9334507 | 40 | 738 |
| events | 6 | 0.9127804 | 0.9538782 | 0.9652527 | 40 | 0.8619612 | 0.9293253 | 0.948804 | 40 | 0.7123632 | 0.8467775 | 0.9074932 | 40 | 951 |
| events | 8 | 0.9471649 | 0.9583506 | 0.9639927 | 39 | 0.8370852 | 0.9194109 | 0.9391704 | 40 | 0.9033332 | 0.8762693 | 0.9262705 | 8 | 1079 |
| events | 10 | 0.8697155 | 0.916222 | 0.9334791 | 40 | 0.8049277 | 0.9035297 | 0.9230229 | 40 | 0.8216511 | 0.8388851 | 0.8838172 | 31 | 839 |
| events | 14 | 0.8978736 | 0.9359783 | 0.9458629 | 40 | 0.747276 | 0.853572 | 0.8881639 | 40 | 0.6969338 | 0.8225597 | 0.8706883 | 40 | 1650 |
| events | 20 | 0.8944967 | 0.9195334 | 0.9302175 | 40 | 0.6896507 | 0.7884541 | 0.8139931 | 40 | 0.7354112 | 0.8090966 | 0.842687 | 40 | 2003 |
| events | 32 | 0.8773004 | 0.9050736 | 0.9104775 | 40 | 0.6104196 | 0.7006874 | 0.7252007 | 40 | 0.744004 | 0.7876208 | 0.8069282 | 40 | 1991 |
| isear | 2 | 0.9382275 | 0.9324235 | 0.9648035 | 18 | 0.9660998 | 0.9630188 | 0.9800206 | 18 | 0.9634582 | 0.9550619 | 0.9765696 | 13 | 0 |
| isear | 3 | 0.9570098 | 0.9645673 | 0.9745372 | 29 | 0.9485188 | 0.9365221 | 0.9674396 | 17 | 0.8898631 | 0.909381 | 0.9623603 | 24 | 73 |
| isear | 4 | 0.9672494 | 0.9789858 | 0.9813897 | 40 | 0.9484201 | 0.9448947 | 0.965703 | 17 | 0.9819515 | 0.9876406 | 0.9896057 | 40 | 0 |
| isear | 6 | 0.873745 | 0.9285728 | 0.9552327 | 40 | 0.9332508 | 0.9360976 | 0.9594358 | 28 | 0.9129302 | 0.9520359 | 0.9674989 | 40 | 83 |
| isear | 8 | 0.9520736 | 0.9654698 | 0.9709164 | 40 | 0.9202803 | 0.9223135 | 0.9427054 | 22 | 0.9566043 | 0.9689008 | 0.9777714 | 39 | 75 |
| isear | 10 | 0.8788525 | 0.9205159 | 0.9386943 | 40 | 0.8977422 | 0.9064394 | 0.9223243 | 28 | 0.8715452 | 0.8891037 | 0.917132 | 32 | 611 |
| isear | 14 | 0.90665 | 0.9501221 | 0.9554051 | 40 | 0.833024 | 0.8778214 | 0.8937808 | 40 | 0.7834593 | 0.8985438 | 0.9183371 | 40 | 1148 |
| isear | 20 | 0.9009737 | 0.9265955 | 0.9340098 | 40 | 0.7315374 | 0.8199075 | 0.845599 | 40 | 0.8415161 | 0.857503 | 0.8775462 | 31 | 1576 |
| isear | 32 | 0.8803113 | 0.9158346 | 0.9230827 | 40 | 0.6194914 | 0.7199048 | 0.7569064 | 40 | 0.7294208 | 0.808945 | 0.829582 | 40 | 1998 |

**4. Verdict.** **Description.** Count simulated trajectories at least as high as the observed statistic. The empirical percentile is pointwise.

**5. Limit.** No selection correction. Gaussian rows omit within-writer dependence. The two views share draws. No direction qualifies here. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-cloud.json](../../../docs/exchange/r42/dec19c/block-206/results/TP225-cloud.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_blind.py](../../../scripts/w39_dec19c_blind.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-206/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [BLIND.md](../../../docs/exchange/r42/dec19c/BLIND.md) · [Report builder](../../../scripts/r48_reports.py)
