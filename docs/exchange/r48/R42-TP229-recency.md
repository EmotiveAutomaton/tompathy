# R42-TP229-recency · Does recent acceptance history outperform equally many older choices?

**1. Question and prediction.** Does recent acceptance history outperform equally many older choices? Compare the latest four and earliest four eligible prior displays. Hold current suggestion odds and shrinkage fixed.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 6646 eligible displays and 688 exclusions from 7,334. Earlier tasks outside the target task fold only. Elapsed 1.129 seconds.

**3. Registered quantities.**

| history | scope | comparison | displays | writers | prompts | rival | candidate | writer gain | lo | hi | prompt gain | lo task | hi task | drop min | drop max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recency | all | early vs cold | 6646 | 42 | 20 | 0.5255346 | 0.5168192 | 0.004226528 | -0.01148615 | 0.01705482 | 0.008297585 | 0.00453824 | 0.0121349 | 0.002708815 | 0.005598856 |
| recency | all | recent vs cold | 6646 | 42 | 20 | 0.5255346 | 0.5161653 | 0.009761368 | 0.002328222 | 0.01770357 | 0.009265242 | 0.004557341 | 0.01508209 | 0.006190899 | 0.01205408 |
| recency | all | recent vs early | 6646 | 42 | 20 | 0.5168192 | 0.5161653 | 0.005534841 | -0.008220968 | 0.02033091 | 0.0009676573 | -0.005116024 | 0.007730208 | 0.001951863 | 0.007578124 |
| recency | all | all vs recent | 6646 | 42 | 20 | 0.5161653 | 0.5040571 | 0.008031073 | -0.00301396 | 0.0198574 | 0.01313562 | 0.004030237 | 0.02249919 | 0.00611108 | 0.01001066 |
| recency | requested | early vs cold | 6602 | 42 | 20 | 0.5233063 | 0.5147641 | 0.004115278 | -0.01095228 | 0.01707986 | 0.00809925 | 0.004276649 | 0.01200453 | 0.002674362 | 0.005560205 |
| recency | requested | recent vs cold | 6602 | 42 | 20 | 0.5233063 | 0.514281 | 0.009511111 | 0.001685481 | 0.0171486 | 0.008875981 | 0.00414232 | 0.01442328 | 0.005909071 | 0.01184195 |
| recency | requested | recent vs early | 6602 | 42 | 20 | 0.5147641 | 0.514281 | 0.005395833 | -0.008272031 | 0.01915753 | 0.0007767309 | -0.005377662 | 0.007736791 | 0.001820558 | 0.007418584 |
| recency | requested | all vs recent | 6602 | 42 | 20 | 0.514281 | 0.502318 | 0.00826165 | -0.003008264 | 0.01934754 | 0.01300683 | 0.003923669 | 0.02251072 | 0.00636999 | 0.01017521 |
| recency | other | early vs cold | 44 | 16 | 14 | 0.8598826 | 0.8251825 | 0.04229689 | -0.02698581 | 0.1127113 | 0.04032138 | -0.0166688 | 0.09639826 | 0.02662459 | 0.06019272 |
| recency | other | recent vs cold | 44 | 16 | 14 | 0.8598826 | 0.7988874 | 0.08537851 | 0.02259434 | 0.1559922 | 0.07579985 | -0.0008252863 | 0.1591086 | 0.07109426 | 0.1034894 |
| recency | other | recent vs early | 44 | 16 | 14 | 0.8251825 | 0.7988874 | 0.04308163 | -0.04835531 | 0.150569 | 0.03547848 | -0.03563831 | 0.1052752 | 0.0280325 | 0.07686482 |
| recency | other | all vs recent | 44 | 16 | 14 | 0.7988874 | 0.7649926 | 0.03294134 | -0.02909761 | 0.1005583 | 0.02293373 | -0.07451817 | 0.1218485 | 0.008555733 | 0.05295305 |

**4. Verdict.** **Description.** Positive paired log-loss gains favor the first named history in each comparison. The primary row is recent vs early across all eligible displays.

**5. Limit.** Writer and prompt intervals use fixed forecasts. History content and timing can both change. No causal or selection claim. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-recency.json](../../../docs/exchange/r42/dec19c/block-210/results/TP229-recency.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_recency.py](../../../scripts/w39_dec19c_recency.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-210/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [COMPLETE_PANEL.md](../../../docs/exchange/r42/dec19c/COMPLETE_PANEL.md) · [Report builder](../../../scripts/r48_reports.py)
