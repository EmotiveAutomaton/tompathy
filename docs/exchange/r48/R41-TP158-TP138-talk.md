# R41-TP158-TP138-talk · Can the relative-score test detect a planted effect at the talk-page sample size?

**1. Question and prediction.** Can the relative-score test detect a planted effect at the talk-page sample size? Keep all six supplied relative-score conditions and repeat each ten times with the observed speaker and conversation sizes.

**2. Source and size.** Class P. Constructed award data using the Wikipedia Talk Pages layout. 36,917 speakers, 125,140 conversations, 384,716 messages in the source layout. Sixty simulated datasets.

**3. Registered quantities.**

| world | param | N_REP | relative_beats_raw_met | relative_beats_raw_missed | relative_beats_raw_undec | relative_beats_raw_void | rank_beats_raw_met | rank_beats_raw_missed | rank_beats_raw_undec | rank_beats_raw_void | med_rmr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R_NONE | 0 | 10 | 0.0000 | 0.2000 | 0.6000 | 0.2000 | 0.1000 | 0.0000 | 0.7000 | 0.2000 | 0.000002 |
| R_RAW | 1.0 | 10 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | -0.017812 |
| R_REL | 4.0 | 10 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2000 | 0.0000 | 0.8000 | 0.0000 | 0.000910 |
| R_REL | 2.0 | 10 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.003449 |
| R_REL | 1.0 | 10 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.008584 |
| R_REL | 0.5 | 10 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.013771 |

**4. Verdict.** **constructed calibration.** The relative-score rule passed in 0/10 null worlds and 10/10 at each of the four planted relative strengths.

**5. Limit.** The supplied award generator uses the observed counts of eligible replies per author and per thread. It randomly assigns the synthetic authors to thread slots. All outcome generators, seeds, thresholds and repetitions are the original ones. The talk-page source supplies only speaker and conversation size distributions, expanded in ascending size. Simulated awards test the operator at this layout; they do not reproduce admin status. The real TP138 talk-page outcome is administrator status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP158-TP138-talk.json](../../../docs/exchange/r41/block-45/results/TP158-TP138-talk.json) · [w39_week41_award_worlds.py](../../../scripts/w39_week41_award_worlds.py) · [Report builder](../../../scripts/r48_reports.py)
