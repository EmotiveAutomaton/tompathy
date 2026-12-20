# R42-TP225-cloud-control · Can smooth data account for apparent agreement between independently rotated axes?

**1. Question and prediction.** Can smooth data account for apparent agreement between independently rotated axes? Compare five-fold mean matches with 40 simulated trajectories at each fixed width.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. Matched length control. 400 simulated fold panels using only training covariance. Elapsed 3385.149 seconds.

**3. Registered quantities.**

| archive | width | overlap observed | overlap null median | overlap null p95 | overlap null >= observed | PCA observed | PCA null median | PCA null p95 | PCA null >= observed | varimax observed | varimax null median | varimax null p95 | varimax null >= observed | rotations at limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | 0.9425345 | 0.9297585 | 0.9694647 | 14 | 0.9696179 | 0.9604208 | 0.9840481 | 15 | 0.8900025 | 0.8937995 | 0.9557328 | 21 | 279 |
| events | 3 | 0.7642172 | 0.8782125 | 0.9290949 | 40 | 0.9494692 | 0.9367434 | 0.9742954 | 16 | 0.5969309 | 0.8386616 | 0.8908522 | 40 | 476 |
| events | 4 | 0.9445458 | 0.967156 | 0.9738274 | 40 | 0.8725055 | 0.9147212 | 0.9423045 | 39 | 0.8281851 | 0.8974309 | 0.9354226 | 40 | 735 |
| events | 6 | 0.9196422 | 0.9544638 | 0.9656515 | 40 | 0.8721312 | 0.9320766 | 0.9500398 | 40 | 0.74343 | 0.8551868 | 0.9119039 | 40 | 913 |
| events | 8 | 0.9466734 | 0.9581155 | 0.9638565 | 39 | 0.8489881 | 0.9204633 | 0.9402759 | 40 | 0.905641 | 0.888492 | 0.9320673 | 11 | 1017 |
| events | 10 | 0.8716805 | 0.9187342 | 0.9371935 | 40 | 0.8120214 | 0.9022219 | 0.9243297 | 40 | 0.8344094 | 0.8423428 | 0.896463 | 28 | 863 |
| events | 14 | 0.8957802 | 0.9350122 | 0.9467045 | 40 | 0.7475908 | 0.8567966 | 0.8877792 | 40 | 0.7154336 | 0.8293495 | 0.866177 | 40 | 1700 |
| events | 20 | 0.8920353 | 0.9196487 | 0.9307852 | 40 | 0.6969231 | 0.7943524 | 0.8160355 | 40 | 0.7318896 | 0.8049322 | 0.8386099 | 40 | 2017 |
| events | 32 | 0.8777942 | 0.9059836 | 0.9113727 | 40 | 0.6185692 | 0.7006589 | 0.732379 | 40 | 0.7541121 | 0.787686 | 0.8059439 | 39 | 2000 |
| isear | 2 | 0.9220083 | 0.9195989 | 0.953494 | 18 | 0.9571823 | 0.9565402 | 0.9750398 | 20 | 0.9525477 | 0.9461919 | 0.9716417 | 17 | 0 |
| isear | 3 | 0.9146279 | 0.9351433 | 0.9581749 | 33 | 0.9303237 | 0.9248076 | 0.9557296 | 18 | 0.8552504 | 0.8917452 | 0.9600545 | 34 | 68 |
| isear | 4 | 0.9665492 | 0.9783179 | 0.9809261 | 40 | 0.9032738 | 0.9210256 | 0.9512187 | 36 | 0.9813019 | 0.9867485 | 0.9883897 | 40 | 0 |
| isear | 6 | 0.9441433 | 0.9612965 | 0.9698842 | 36 | 0.9284334 | 0.93277 | 0.9487822 | 26 | 0.9568565 | 0.9690918 | 0.9776304 | 32 | 116 |
| isear | 8 | 0.9511002 | 0.9628243 | 0.9689648 | 37 | 0.9290455 | 0.9232023 | 0.9451038 | 13 | 0.9524261 | 0.9594602 | 0.9702186 | 31 | 490 |
| isear | 10 | 0.8995749 | 0.9248831 | 0.9416114 | 39 | 0.9038529 | 0.9123746 | 0.9308922 | 28 | 0.8260172 | 0.8690175 | 0.9052445 | 37 | 806 |
| isear | 14 | 0.9283386 | 0.9573371 | 0.9609402 | 40 | 0.8574622 | 0.8874538 | 0.905141 | 40 | 0.8427969 | 0.9001045 | 0.919131 | 40 | 1251 |
| isear | 20 | 0.9050784 | 0.9252812 | 0.9315925 | 40 | 0.7989456 | 0.8348681 | 0.8558778 | 40 | 0.849398 | 0.8506014 | 0.8768982 | 21 | 1482 |
| isear | 32 | 0.8828395 | 0.915781 | 0.923411 | 40 | 0.6534536 | 0.7305427 | 0.751532 | 40 | 0.7539463 | 0.8150388 | 0.8442623 | 40 | 1909 |

**4. Verdict.** **Description.** Count simulated trajectories at least as high as the observed statistic. The empirical percentile is pointwise.

**5. Limit.** No selection correction. Gaussian rows omit within-writer dependence. The two views share draws. No direction qualifies here. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-cloud-control.json](../../../docs/exchange/r42/dec19c/block-206/results/TP225-cloud-control.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_blind.py](../../../scripts/w39_dec19c_blind.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-206/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [BLIND.md](../../../docs/exchange/r42/dec19c/BLIND.md) · [Report builder](../../../scripts/r48_reports.py)
