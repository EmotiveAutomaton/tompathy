# R42-TP176-bind · Who wrote the validation events, and how closely do the independent readings agree?

**1. Question and prediction.** Who wrote the validation events, and how closely do the independent readings agree? First two versus remaining three by event-specific hash of the reader key. Correlate the two human groups per rating and the two model readings of signed pleasantness.

**2. Source and size.** Class P. Crowd-enVENT writer reports and its independent human validation sample. 1,200 events from 1,200 writers. Five human ratings per event, 6,000 total, from 1,217 readers.

**3. Registered quantities.**

| Rating | Paired events | Pearson correlation |
| --- | --- | --- |
| accept_conseq | 1200 | 0.1975096 |
| attention | 1200 | 0.442833 |
| chance_control | 1200 | 0.5596525 |
| chance_responsblt | 1200 | 0.5695015 |
| effort | 1200 | 0.5740502 |
| familiarity | 1200 | 0.6212629 |
| goal_relevance | 1200 | 0.6000289 |
| goal_support | 1200 | 0.7534735 |
| intensity | 1200 | 0.5951329 |
| not_consider | 1200 | 0.7109434 |
| other_control | 1200 | 0.6466415 |
| other_responsblt | 1200 | 0.7576753 |
| pleasantness | 1200 | 0.8830914 |
| predict_conseq | 1200 | 0.4254055 |
| predict_event | 1200 | 0.5752114 |
| self_control | 1200 | 0.6266983 |
| self_responsblt | 1200 | 0.7703974 |
| social_norms | 1200 | 0.7212546 |
| standards | 1200 | 0.6985482 |
| suddenness | 1200 | 0.6860476 |
| unpleasantness | 1200 | 0.8607007 |
| urgency | 1200 | 0.4559508 |
| Model B and W signed pleasantness | 1200 | 0.9337571 |

**4. Verdict.** **source bound.** The two human groups agreed most on pleasantness (.8831) and least on accepting consequences (.1975). The model readers’ signed pleasantness correlated .9338.

**5. Limit.** Agreement measures reliability. Predicting the writer’s own answers versus the five human readers requires the two registered fits. The primary appraisal comparison used one writer per event here. Neither fitted comparison enters this binding.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP176-bind.json](../../../docs/exchange/r42/block-33/results/TP176-bind.json) · [w39_week42_topup_bindings.py](../../../scripts/w39_week42_topup_bindings.py) · [Report builder](../../../scripts/r48_reports.py)
