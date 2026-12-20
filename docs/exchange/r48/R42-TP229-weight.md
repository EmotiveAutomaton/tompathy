# R42-TP229-weight · Do more earlier choices help through the estimated rate or its weight?

**1. Question and prediction.** Do more earlier choices help through the estimated rate or its weight? Replace the recent-four rate with the all-history rate at fixed weight four. Then change only the weight. Check the reverse order.

**2. Source and size.** Class P. CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting. 6,646 of 7,334 displays on 42 writers and 20 prompts. Require eight earlier displays outside the held task fold and unambiguous boundaries. Elapsed 1.577 seconds.

**3. Registered quantities.**

| subset | rival | candidate | displays | writers | prompts | rival loss | candidate loss | writer gain | lo | hi | prompt gain | lo task | hi task | drop min | drop max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | recent-four | all-four | 6646 | 42 | 20 | 0.5161653 | 0.5108804 | 0.00212095 | -0.004286874 | 0.008844445 | 0.005349712 | 0.001647085 | 0.009205429 | 0.0008843903 | 0.004781015 |
| all | all-four | all-full | 6646 | 42 | 20 | 0.5108804 | 0.5040571 | 0.005910122 | -0.002429905 | 0.01434658 | 0.007785904 | -0.0002101379 | 0.01607895 | 0.004368264 | 0.007510438 |
| all | recent-four | recent-full | 6646 | 42 | 20 | 0.5161653 | 0.6315536 | -0.05478602 | -0.08175451 | -0.03318594 | -0.1270244 | -0.1577494 | -0.09678163 | -0.06083745 | -0.05081915 |
| all | recent-full | all-full | 6646 | 42 | 20 | 0.6315536 | 0.5040571 | 0.06281709 | 0.03491898 | 0.09283692 | 0.14016 | 0.1114074 | 0.1713994 | 0.05796642 | 0.07084811 |
| requested | recent-four | all-four | 6602 | 42 | 20 | 0.514281 | 0.5087793 | 0.00240539 | -0.003996005 | 0.008947763 | 0.005605921 | 0.00155539 | 0.009481191 | 0.001198389 | 0.005063347 |
| requested | all-four | all-full | 6602 | 42 | 20 | 0.5087793 | 0.502318 | 0.00585626 | -0.002916817 | 0.01434826 | 0.007400912 | -0.001024702 | 0.01589595 | 0.004279036 | 0.007512291 |
| requested | recent-four | recent-full | 6602 | 42 | 20 | 0.514281 | 0.6307866 | -0.05530768 | -0.08178373 | -0.0335875 | -0.1281209 | -0.158697 | -0.09954071 | -0.06141444 | -0.05149526 |
| requested | recent-full | all-full | 6602 | 42 | 20 | 0.6307866 | 0.502318 | 0.06356933 | 0.03643447 | 0.09341901 | 0.1411277 | 0.1127368 | 0.1703337 | 0.05881068 | 0.07158965 |
| other | recent-four | all-four | 44 | 16 | 14 | 0.7988874 | 0.8261466 | -0.0449545 | -0.09160549 | 0.0002493367 | -0.039095 | -0.1083678 | 0.03244816 | -0.05848104 | -0.03369746 |
| other | all-four | all-full | 44 | 16 | 14 | 0.8261466 | 0.7649926 | 0.07789584 | 0.01580253 | 0.1464304 | 0.06202874 | -0.008713327 | 0.1367433 | 0.05872762 | 0.09357417 |
| other | recent-four | recent-full | 44 | 16 | 14 | 0.7988874 | 0.746633 | 0.1176397 | 0.0007188199 | 0.2461191 | 0.03932029 | -0.2333426 | 0.276436 | 0.07342053 | 0.1674089 |
| other | recent-full | all-full | 44 | 16 | 14 | 0.746633 | 0.7649926 | -0.08469833 | -0.2231172 | 0.05753872 | -0.01638656 | -0.2988552 | 0.3435977 | -0.1387504 | -0.04978794 |

**4. Verdict.** **Description.** First term identifies the rate, second the weight. Positive nats favor the candidate. Fixed forecasts are resampled 2,000 times by writer and by prompt.

**5. Limit.** Recent-full deliberately treats four observations as strongly as the full history. Subsets overlap. No benefit, endorsement or selection inference. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP229-weight.json](../../../docs/exchange/r42/dec19c/block-212/results/TP229-weight.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_sunday.py](../../../scripts/w39_dec19c_sunday.py) · [workstation_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-212/workstation_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [SUNDAY_CONTROLS.md](../../../docs/exchange/r42/dec19c/SUNDAY_CONTROLS.md) · [Report builder](../../../scripts/r48_reports.py)
