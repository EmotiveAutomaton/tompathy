# R42-TP206-held · Do two free dimensions predict new respondents better than one?

**1. Question and prediction.** Do two free dimensions predict new respondents better than one? A second free dimension may improve prediction while leaving information in the full table.

**2. Source and size.** Class P. ISEAR, six non-joy feelings and five coping codes. Fixed norms from Warriner, Kuperman and Brysbaert (2013). 6,343 answers from 1,096 respondents. TP206 count table reproduced exactly. 0.318 seconds.

**3. Registered quantities.**

| Test set | Model | People | Answers | Loss in nats | Savings using b2 | Low | High |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pooled | 0 | 1096 | 6343 | 1.555775 | 0.03298044 | 0.02636725 | 0.03957195 |
| Pooled | b1 | 1096 | 6343 | 1.534371 | 0.01157634 | 0.007649392 | 0.01548093 |
| Pooled | b2 | 1096 | 6343 | 1.522794 | 0 | 0 | 0 |
| Pooled | c | 1096 | 6343 | 1.537308 | 0.01451369 | 0.009794313 | 0.01938485 |
| Pooled | c3 | 1096 | 6343 | 1.531933 | 0.009138132 | 0.003814758 | 0.01452199 |
| Pooled | table | 1096 | 6343 | 1.516848 | -0.005946239 | -0.008664574 | -0.003407191 |
| Half 1 | 0 | 548 | 3162 | 1.554009 | 0.03504766 | 0.02547168 | 0.04419826 |
| Half 1 | b1 | 548 | 3162 | 1.531462 | 0.01250086 | 0.007174975 | 0.01742752 |
| Half 1 | b2 | 548 | 3162 | 1.518962 | 0 | 0 | 0 |
| Half 1 | c | 548 | 3162 | 1.53571 | 0.01674881 | 0.01073634 | 0.02287512 |
| Half 1 | c3 | 548 | 3162 | 1.530579 | 0.01161734 | 0.004428356 | 0.01894879 |
| Half 1 | table | 548 | 3162 | 1.513888 | -0.005073607 | -0.009026947 | -0.001072494 |
| Half 2 | 0 | 548 | 3181 | 1.55753 | 0.03092556 | 0.02173842 | 0.04060147 |
| Half 2 | b1 | 548 | 3181 | 1.537262 | 0.01065734 | 0.0049355 | 0.01643113 |
| Half 2 | b2 | 548 | 3181 | 1.526604 | 0 | 0 | 0 |
| Half 2 | c | 548 | 3181 | 1.538896 | 0.01229193 | 0.005140287 | 0.01948341 |
| Half 2 | c3 | 548 | 3181 | 1.533278 | 0.006673731 | -0.0008796514 | 0.01417224 |
| Half 2 | table | 548 | 3181 | 1.519791 | -0.00681366 | -0.01017429 | -0.003628427 |

**4. Verdict.** **exploratory.** Two free dimensions saved .011576 nats per answer over one [.007649, .015481]. A direct smoothed table saved a further .005946 [.003407, .008665]. Both directions repeated in both halves.

**5. Limit.** The same study supplied both halves. Intervals condition on the fitted predictions. Predictive compression cannot establish the number of underlying psychological processes. Train on each TP168 half and predict the other. 0 is independence, b1 and b2 are one and two free dimensions, c and c3 are two and three fixed norms. Table adds .5 per cell. Compare answer-weighted log losses with 2,000 paired person draws within test halves. Positive savings favour b2.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP206-held.json](../../../docs/exchange/r42/block-133/results/TP206-held.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [EXPLORATORY.md](../../../docs/exchange/r42/block-133/EXPLORATORY.md) · [w39_week42_r45_followup.py](../../../scripts/w39_week42_r45_followup.py) · [test_w39_week42_r45_followup.py](../../../scripts/test_w39_week42_r45_followup.py) · [R42-TP206-fits.md](../../../docs/exchange/r48/R42-TP206-fits.md) · [w39_week42_r45_b.py](../../../scripts/w39_week42_r45_b.py) · [Report builder](../../../scripts/r48_reports.py)
