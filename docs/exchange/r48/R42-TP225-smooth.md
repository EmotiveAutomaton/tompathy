# R42-TP225-smooth · Can a smooth cloud reproduce the observed direction stability?

**1. Question and prediction.** Can a smooth cloud reproduce the observed direction stability? Compare development reconstruction and half-split matching at fixed width and method.

**2. Source and size.** Class P. Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released. 2880 fits using simulated draws with training covariance in expectation. Elapsed 3112.636 seconds.

**3. Registered quantities.**

| source | K | method | fits | development R2 vs mean | mean median half-match | dead | s/fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| events | 2 | PCA | 40 | 0.1635784 | 0.9628946 | 0 | 0.1535168 |
| events | 2 | cone | 40 | 0.1234046 | 0.9472029 | 0 | 0.274289 |
| events | 2 | hard | 40 | 0.06793679 | 0.9899183 | 0 | 0.8100794 |
| events | 2 | simplex | 40 | -0.2197657 | 0.103985 | 0 | 1.829068 |
| events | 3 | PCA | 40 | 0.2125408 | 0.9356983 | 0 | 0.1494233 |
| events | 3 | cone | 40 | 0.1639571 | 0.7768902 | 0 | 0.312208 |
| events | 3 | hard | 40 | 0.08995979 | 0.7930499 | 0 | 0.8979887 |
| events | 3 | simplex | 40 | -0.1305249 | 0.1445882 | 0 | 2.020359 |
| events | 4 | PCA | 40 | 0.2593347 | 0.9148285 | 0 | 0.1505244 |
| events | 4 | cone | 40 | 0.2122238 | 0.6529626 | 0 | 0.3042186 |
| events | 4 | hard | 40 | 0.1067522 | 0.7787654 | 0 | 0.8449207 |
| events | 4 | simplex | 40 | -0.07667703 | 0.1472514 | 0 | 2.016605 |
| events | 6 | PCA | 40 | 0.3284384 | 0.9338943 | 0 | 0.1500075 |
| events | 6 | cone | 40 | 0.2968089 | 0.6262692 | 0 | 0.341863 |
| events | 6 | hard | 40 | 0.130356 | 0.7114841 | 0 | 0.9917931 |
| events | 6 | simplex | 40 | 0.0131878 | 0.2028168 | 0 | 2.209397 |
| events | 8 | PCA | 40 | 0.3812089 | 0.9221743 | 0 | 0.1443944 |
| events | 8 | cone | 40 | 0.354823 | 0.5748331 | 0 | 0.376704 |
| events | 8 | hard | 40 | 0.143817 | 0.7079479 | 0 | 0.98991 |
| events | 8 | simplex | 40 | 0.05821084 | 0.2044556 | 0 | 2.386689 |
| events | 10 | PCA | 40 | 0.4217654 | 0.9057208 | 0 | 0.1508126 |
| events | 10 | cone | 40 | 0.3997785 | 0.5269073 | 0 | 0.4087957 |
| events | 10 | hard | 40 | 0.1540605 | 0.7135727 | 0 | 1.135527 |
| events | 10 | simplex | 40 | 0.09739087 | 0.2338845 | 0 | 2.675519 |
| events | 14 | PCA | 40 | 0.4903481 | 0.863048 | 0 | 0.152689 |
| events | 14 | cone | 40 | 0.4715679 | 0.4668211 | 0 | 0.5068577 |
| events | 14 | hard | 40 | 0.1684649 | 0.7141739 | 0.025 | 1.316897 |
| events | 14 | simplex | 40 | 0.147062 | 0.2339354 | 0 | 3.019852 |
| events | 20 | PCA | 40 | 0.5651168 | 0.7874768 | 0 | 0.1525991 |
| events | 20 | cone | 40 | 0.5465795 | 0.4416064 | 0 | 0.6371777 |
| events | 20 | hard | 40 | 0.181844 | 0.7108312 | 0.05 | 1.531951 |
| events | 20 | simplex | 40 | 0.2000885 | 0.2503177 | 0 | 3.713058 |
| events | 32 | PCA | 40 | 0.662254 | 0.7125789 | 0 | 0.1561261 |
| events | 32 | cone | 40 | 0.6397183 | 0.3980199 | 0 | 0.8798474 |
| events | 32 | hard | 40 | 0.1968784 | 0.687409 | 0.1 | 2.068259 |
| events | 32 | simplex | 40 | 0.2575058 | 0.2780021 | 0 | 5.095 |
| isear | 2 | PCA | 40 | 0.1669085 | 0.9612999 | 0 | 0.128202 |
| isear | 2 | cone | 40 | 0.1245955 | 0.9458403 | 0 | 0.2237239 |
| isear | 2 | hard | 40 | 0.06822693 | 0.9898647 | 0 | 0.714292 |
| isear | 2 | simplex | 40 | -0.2236272 | 0.1085054 | 0 | 1.548428 |
| isear | 3 | PCA | 40 | 0.2216148 | 0.941966 | 0 | 0.125095 |
| isear | 3 | cone | 40 | 0.1675142 | 0.7479539 | 0 | 0.2640199 |
| isear | 3 | hard | 40 | 0.09144009 | 0.7669838 | 0 | 0.797477 |
| isear | 3 | simplex | 40 | -0.1381182 | 0.1290002 | 0 | 1.660023 |
| isear | 4 | PCA | 40 | 0.2688584 | 0.9490362 | 0 | 0.1238361 |
| isear | 4 | cone | 40 | 0.2214019 | 0.7065957 | 0 | 0.2495061 |
| isear | 4 | hard | 40 | 0.1089746 | 0.7320805 | 0 | 0.7089872 |
| isear | 4 | simplex | 40 | -0.07152045 | 0.1591615 | 0 | 1.634124 |
| isear | 6 | PCA | 40 | 0.3335572 | 0.9385197 | 0 | 0.1267455 |
| isear | 6 | cone | 40 | 0.3012849 | 0.6314147 | 0 | 0.3026122 |
| isear | 6 | hard | 40 | 0.1342896 | 0.7526877 | 0 | 0.8770831 |
| isear | 6 | simplex | 40 | 0.010241 | 0.1930694 | 0 | 1.859565 |
| isear | 8 | PCA | 40 | 0.3895491 | 0.9207598 | 0 | 0.1265953 |
| isear | 8 | cone | 40 | 0.3606504 | 0.5657178 | 0 | 0.3139432 |
| isear | 8 | hard | 40 | 0.1481882 | 0.7609251 | 0 | 0.8573415 |
| isear | 8 | simplex | 40 | 0.06382046 | 0.2215911 | 0 | 1.991779 |
| isear | 10 | PCA | 40 | 0.4326759 | 0.9079512 | 0 | 0.1234986 |
| isear | 10 | cone | 40 | 0.4105573 | 0.5226449 | 0 | 0.3687067 |
| isear | 10 | hard | 40 | 0.1584647 | 0.7361195 | 0 | 0.9703091 |
| isear | 10 | simplex | 40 | 0.1029873 | 0.2241058 | 0 | 2.271445 |
| isear | 14 | PCA | 40 | 0.501672 | 0.8754173 | 0 | 0.1296723 |
| isear | 14 | cone | 40 | 0.4834827 | 0.4804976 | 0 | 0.4275032 |
| isear | 14 | hard | 40 | 0.1722488 | 0.7242659 | 0 | 1.136373 |
| isear | 14 | simplex | 40 | 0.1505945 | 0.2366395 | 0 | 2.586176 |
| isear | 20 | PCA | 40 | 0.5733558 | 0.8234312 | 0 | 0.1308063 |
| isear | 20 | cone | 40 | 0.5553165 | 0.4422756 | 0 | 0.5364722 |
| isear | 20 | hard | 40 | 0.1863496 | 0.7176735 | 0 | 1.315697 |
| isear | 20 | simplex | 40 | 0.2041205 | 0.2538383 | 0 | 3.126019 |
| isear | 32 | PCA | 40 | 0.6673481 | 0.7241788 | 0 | 0.1344524 |
| isear | 32 | cone | 40 | 0.6448934 | 0.4034746 | 0 | 0.7392073 |
| isear | 32 | hard | 40 | 0.202315 | 0.696509 | 0.075 | 1.787859 |
| isear | 32 | simplex | 40 | 0.2595395 | 0.2848773 | 0 | 4.456999 |

**4. Verdict.** **Description.** A covariance control can reproduce stable axes without discrete groups.

**5. Limit.** Simulated data only. The generator uses training moments within each split. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP225-smooth.json](../../../docs/exchange/r42/dec19c/block-198/results/TP225-smooth.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_geometry.py](../../../scripts/w39_dec19c_geometry.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-198/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [RESERVE.md](../../../docs/exchange/r42/dec19c/RESERVE.md) · [Report builder](../../../scripts/r48_reports.py)
