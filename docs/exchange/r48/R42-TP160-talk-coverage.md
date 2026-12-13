# R42-TP160-talk-coverage · Could missing ratings reverse the pleasantness difference between administrators and other speakers?

**1. Question and prediction.** Could missing ratings reverse the pleasantness difference between administrators and other speakers? Exploratory follow-up to Q81. Weight speakers equally within each role. Bound the full means by assigning the opposite scale endpoints to the missing messages in the two groups. Separately resample whole speakers within role 2,000 times for the missing-rate difference.

**2. Source and size.** Class P. The public Wikipedia talk-page administrator flag and reader B scores from Q80 and Q81. ConvoKit Wiki corpus, CC BY-SA 4.0. 190,368 messages from 2,948 speakers. Signed pleasantness ranges from −4 to +4. The available means use 203 administrators and 2,742 other speakers.

**3. Registered quantities.**

| Role | Speakers | Messages | Usable | Unscored speakers | Missing, equal speaker weight | Missing, equal message weight | Available mean | Full mean minimum | Full mean maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| administrator | 203 | 16252 | 15981 | 0 | 0.01332366 | 0.01667487 | 0.4961216 | 0.4238803 | 0.5304695 |
| other | 2745 | 174116 | 172211 | 3 | 0.0130273 | 0.01094098 | 0.5004913 | 0.44444 | 0.5486585 |

**4. Verdict.** **descriptive sign can reverse.** Administrators averaged .00437 points lower on the available readings. Possible differences across the full roster range from −.12478 to +.08603. The sign can reverse. Their missing fraction averaged .00030 higher per speaker (95% speaker interval −.00819 to +.01287).

**5. Limit.** The range covers extreme completions of the signed scale for a descriptive group mean. It gives no bound for the held-out predictive lead. The bootstrap interval describes only the difference in missing fractions. The full TP160-talk verdict stands. TP160-talk-missing was registered to test the ordinary predictive lead under five ways of handling missing answers that are the same for both roles.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-talk-coverage.json](../../../docs/exchange/r42/block-38/results/TP160-talk-coverage.json) · [w39_week42_talk_coverage_registration.json](../../../scripts/w39_week42_talk_coverage_registration.json) · [w39_week42_talk_coverage.py](../../../scripts/w39_week42_talk_coverage.py) · [R42-Q81.md](../../../docs/exchange/r48/R42-Q81.md) · [R42-TP160-talk.md](../../../docs/exchange/r48/R42-TP160-talk.md) · [w39_week42_talk_sensitivity_registration.json](../../../scripts/w39_week42_talk_sensitivity_registration.json) · [Report builder](../../../scripts/r48_reports.py)
