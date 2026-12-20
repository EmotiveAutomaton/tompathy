# R42-TP229-propensity · Does knowing past positions help beyond knowing how often the writer accepts?

**1. Question and prediction.** Does knowing past positions help beyond knowing how often the writer accepts? Compare the six-way history forecast with an acceptance-only update that preserves the ordinary option odds.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 7,334 displays on 60 writers and 20 tasks. The conditional outcome uses chosen displays only. Elapsed 6.609 seconds.

**3. Registered quantities.**

| depth | scope | comparison | displays | writers | prompts | rival | candidate | writer gain | lo | hi | prompt gain | lo task | hi task | drop min | drop max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | all | gate only vs cold | 7334 | 60 | 20 | 1.751053 | 1.748519 | 0.003467778 | 0.0007231389 | 0.006514508 | 0.00258381 | 0.0004287006 | 0.004429228 | 0.00231607 | 0.004133361 |
| 1 | all | full vs gate only | 7334 | 60 | 20 | 1.748519 | 1.749607 | 0.0006302017 | -0.004112747 | 0.00578512 | -0.002359107 | -0.005354244 | 0.0006377473 | -0.0005318948 | 0.003707225 |
| 1 | all | full vs gate only on acceptance | 7334 | 60 | 20 | 0.5283392 | 0.5283505 | 8.690609e-05 | -4.392114e-05 | 0.000236676 | 2.759124e-06 | -8.248558e-05 | 9.788946e-05 | 4.505385e-05 | 0.0001286076 |
| 1 | all | choice given acceptance | 5699 | 60 | 20 | 1.57024 | 1.571626 | 0.001011686 | -0.004986677 | 0.007093894 | -0.002831434 | -0.006759973 | 0.00109263 | -0.0008038426 | 0.003995165 |
| 1 | requested | gate only vs cold | 7281 | 60 | 20 | 1.752379 | 1.749951 | 0.003425009 | 0.0007045468 | 0.00639776 | 0.002454297 | 0.0004630257 | 0.004447253 | 0.002303845 | 0.004102105 |
| 1 | requested | full vs gate only | 7281 | 60 | 20 | 1.749951 | 1.750941 | 0.0008819724 | -0.003557801 | 0.005696428 | -0.002270195 | -0.005349299 | 0.0007556657 | -0.000295198 | 0.003957776 |
| 1 | requested | full vs gate only on acceptance | 7281 | 60 | 20 | 0.5259395 | 0.525956 | 8.114197e-05 | -4.566013e-05 | 0.0002156329 | -1.613565e-06 | -9.122227e-05 | 9.611007e-05 | 3.92279e-05 | 0.0001205195 |
| 1 | requested | choice given acceptance | 5675 | 60 | 20 | 1.570401 | 1.57165 | 0.001162448 | -0.004790657 | 0.00752393 | -0.002706072 | -0.006541134 | 0.001379784 | -0.0006465767 | 0.004145379 |
| 1 | other | gate only vs cold | 53 | 21 | 14 | 1.568869 | 1.551805 | 0.02028642 | -0.009923311 | 0.05060815 | 0.02711132 | -0.01032866 | 0.07088087 | 0.010219 | 0.02915568 |
| 1 | other | full vs gate only | 53 | 21 | 14 | 1.551805 | 1.566335 | -0.01591593 | -0.03090477 | -0.003237185 | -0.01660924 | -0.03118299 | -0.002994631 | -0.0199918 | -0.01242405 |
| 1 | other | full vs gate only on acceptance | 53 | 21 | 14 | 0.8580003 | 0.8573022 | 0.0007919894 | -0.0006721134 | 0.002297089 | 0.0005348117 | -0.0008858276 | 0.002144352 | 0.0004175013 | 0.001100813 |
| 1 | other | choice given acceptance | 24 | 12 | 10 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 4 | all | gate only vs cold | 7334 | 60 | 20 | 1.751053 | 1.741906 | 0.005482138 | 0.001068217 | 0.009808 | 0.008645587 | 0.004191891 | 0.01366947 | 0.004711676 | 0.007209144 |
| 4 | all | full vs gate only | 7334 | 60 | 20 | 1.741906 | 1.741608 | 0.005264465 | -0.003372789 | 0.01476649 | -0.00119092 | -0.009168308 | 0.006949893 | 0.003312384 | 0.007172489 |
| 4 | all | full vs gate only on acceptance | 7334 | 60 | 20 | 0.5217265 | 0.5217358 | 0.0001662464 | -9.133891e-05 | 0.0004385733 | -2.234615e-05 | -0.0002005878 | 0.0001431987 | 8.589963e-05 | 0.0002558585 |
| 4 | all | choice given acceptance | 5699 | 60 | 20 | 1.57024 | 1.569845 | 0.008739231 | -0.004056589 | 0.02174544 | -0.0007880334 | -0.01130594 | 0.009861509 | 0.005670807 | 0.01132582 |
| 4 | requested | gate only vs cold | 7281 | 60 | 20 | 1.752379 | 1.743538 | 0.005193691 | 0.0005840732 | 0.00953267 | 0.008303884 | 0.003742139 | 0.0128952 | 0.004461075 | 0.006956022 |
| 4 | requested | full vs gate only | 7281 | 60 | 20 | 1.743538 | 1.742908 | 0.006279793 | -0.003051483 | 0.01616407 | -0.0009103155 | -0.009205185 | 0.007364446 | 0.004346054 | 0.008085731 |
| 4 | requested | full vs gate only on acceptance | 7281 | 60 | 20 | 0.5195266 | 0.5195284 | 0.0002035859 | -3.787632e-05 | 0.0004751429 | -1.483462e-05 | -0.0001911785 | 0.0001543451 | 0.0001175774 | 0.0002903681 |
| 4 | requested | choice given acceptance | 5675 | 60 | 20 | 1.570401 | 1.569591 | 0.009632111 | -0.003605567 | 0.02292179 | -0.0004252326 | -0.01110602 | 0.0101066 | 0.006624117 | 0.01223471 |
| 4 | other | gate only vs cold | 53 | 21 | 14 | 1.568869 | 1.517751 | 0.05857006 | 0.01311083 | 0.1134774 | 0.07041428 | -0.002438178 | 0.150525 | 0.0413513 | 0.0719098 |
| 4 | other | full vs gate only | 53 | 21 | 14 | 1.517751 | 1.563049 | -0.05731079 | -0.09630769 | -0.02333805 | -0.05119073 | -0.09635428 | -0.01534081 | -0.07349252 | -0.04087589 |
| 4 | other | full vs gate only on acceptance | 53 | 21 | 14 | 0.8239464 | 0.824977 | -0.001566287 | -0.006758387 | 0.002978785 | -0.0006493727 | -0.004760493 | 0.004166649 | -0.00279409 | 0.0005096067 |
| 4 | other | choice given acceptance | 24 | 12 | 10 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 8 | all | gate only vs cold | 7334 | 60 | 20 | 1.751053 | 1.736952 | 0.008495729 | 0.002920515 | 0.01451474 | 0.01432755 | 0.008116033 | 0.02060561 | 0.007521489 | 0.00990136 |
| 8 | all | full vs gate only | 7334 | 60 | 20 | 1.736952 | 1.735778 | 0.002929844 | -0.005051504 | 0.01148797 | -0.00110323 | -0.01162111 | 0.01035831 | 0.0002096254 | 0.004716912 |
| 8 | all | full vs gate only on acceptance | 7334 | 60 | 20 | 0.516773 | 0.5168031 | 1.547304e-05 | -0.0001754617 | 0.0002390861 | -5.270288e-05 | -0.0002931094 | 0.0001863865 | -6.495059e-05 | 7.153453e-05 |
| 8 | all | choice given acceptance | 5699 | 60 | 20 | 1.57024 | 1.56869 | 0.006118598 | -0.005394418 | 0.02045211 | -0.0007305777 | -0.01417121 | 0.01311861 | 0.002732798 | 0.008805979 |
| 8 | requested | gate only vs cold | 7281 | 60 | 20 | 1.752379 | 1.73869 | 0.00826515 | 0.002827971 | 0.01410151 | 0.0139358 | 0.007873255 | 0.02033691 | 0.007266335 | 0.009805844 |
| 8 | requested | full vs gate only | 7281 | 60 | 20 | 1.73869 | 1.737168 | 0.003586882 | -0.0043194 | 0.01222912 | -0.0008292548 | -0.01144507 | 0.009935364 | 0.0008918291 | 0.005436114 |
| 8 | requested | full vs gate only on acceptance | 7281 | 60 | 20 | 0.5146786 | 0.5146983 | 2.173601e-05 | -0.0001869248 | 0.0002152403 | -3.821019e-05 | -0.000312503 | 0.000211066 | -6.783307e-05 | 8.41055e-05 |
| 8 | requested | choice given acceptance | 5675 | 60 | 20 | 1.570401 | 1.568423 | 0.006898795 | -0.004926891 | 0.02020229 | -0.0003768182 | -0.01439233 | 0.01405887 | 0.003566316 | 0.009598811 |
| 8 | other | gate only vs cold | 53 | 21 | 14 | 1.568869 | 1.498293 | 0.08820327 | 0.02088326 | 0.1667143 | 0.1007311 | 0.03947284 | 0.1607238 | 0.06582903 | 0.109515 |
| 8 | other | full vs gate only | 53 | 21 | 14 | 1.498293 | 1.544873 | -0.05860897 | -0.1172304 | -0.0109639 | -0.009637737 | -0.07914999 | 0.07222867 | -0.07262035 | -0.03509732 |
| 8 | other | full vs gate only on acceptance | 53 | 21 | 14 | 0.8044882 | 0.8059521 | -0.001004561 | -0.006073437 | 0.003878725 | -0.0007035046 | -0.00898103 | 0.007409709 | -0.002688133 | 0.0006414745 |
| 8 | other | choice given acceptance | 24 | 12 | 10 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| all | all | gate only vs cold | 7334 | 60 | 20 | 1.751053 | 1.730114 | 0.01237813 | 0.003902742 | 0.02096683 | 0.02084826 | 0.01098723 | 0.03132248 | 0.01075638 | 0.01455606 |
| all | all | full vs gate only | 7334 | 60 | 20 | 1.730114 | 1.731651 | 0.00171856 | -0.009412562 | 0.01462208 | -0.006517294 | -0.04011059 | 0.02417521 | -0.001655049 | 0.007374034 |
| all | all | full vs gate only on acceptance | 7334 | 60 | 20 | 0.5099342 | 0.5100137 | 5.532875e-05 | -0.000371334 | 0.0004190977 | -0.0003330867 | -0.001078767 | 0.0002547494 | -0.0001051911 | 0.0001418629 |
| all | all | choice given acceptance | 5699 | 60 | 20 | 1.57024 | 1.572116 | 0.004960226 | -0.01208786 | 0.02477843 | -0.004317767 | -0.04238747 | 0.03507944 | 0.0004341515 | 0.01232221 |
| all | requested | gate only vs cold | 7281 | 60 | 20 | 1.752379 | 1.731943 | 0.01207528 | 0.003487183 | 0.02140249 | 0.02035137 | 0.009969966 | 0.03098593 | 0.01047518 | 0.01426251 |
| all | requested | full vs gate only | 7281 | 60 | 20 | 1.731943 | 1.733358 | 0.002874137 | -0.008558953 | 0.01548517 | -0.006293399 | -0.03686264 | 0.02467868 | -0.0004933444 | 0.008530284 |
| all | requested | full vs gate only on acceptance | 7281 | 60 | 20 | 0.5079322 | 0.5080007 | 8.781249e-05 | -0.0002926021 | 0.0004389701 | -0.0003141965 | -0.001122241 | 0.0003062336 | -8.353668e-05 | 0.0001767392 |
| all | requested | choice given acceptance | 5675 | 60 | 20 | 1.570401 | 1.572128 | 0.005941176 | -0.01189392 | 0.0252877 | -0.004106256 | -0.04381081 | 0.03234252 | 0.001401999 | 0.01329625 |
| all | other | gate only vs cold | 53 | 21 | 14 | 1.568869 | 1.478776 | 0.1009224 | 0.02489906 | 0.1754364 | 0.1042806 | 0.0206082 | 0.1991668 | 0.07576221 | 0.1170703 |
| all | other | full vs gate only | 53 | 21 | 14 | 1.478776 | 1.497141 | -0.03521453 | -0.09004886 | 0.01880666 | -0.0004740423 | -0.04816225 | 0.04299826 | -0.05307157 | 0.002562474 |
| all | other | full vs gate only on acceptance | 53 | 21 | 14 | 0.7849717 | 0.7865594 | -0.0006387425 | -0.010023 | 0.008482817 | -0.002587183 | -0.01542591 | 0.00935059 | -0.003978239 | 0.002929461 |
| all | other | choice given acceptance | 24 | 12 | 10 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

**4. Verdict.** **Description.** Gains favor the candidate. Uncertainty groups fixed predictions by writer and by prompt. Drop limits omit one prompt at a time.

**5. Limit.** Observed history is not exchangeable across writers, tasks or ordered suggestions. No randomization claim. The request groups and four depths overlap. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-propensity.json](../../../docs/exchange/r42/dec19c/block-200/results/TP229-propensity.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_propensity.py](../../../scripts/w39_dec19c_propensity.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-200/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [PROPENSITY.md](../../../docs/exchange/r42/dec19c/PROPENSITY.md) · [Report builder](../../../scripts/r48_reports.py)
