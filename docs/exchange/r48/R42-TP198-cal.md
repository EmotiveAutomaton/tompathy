# R42-TP198-cal · Can the split comparison recover a planted opposing pair for each eligible strategy?

**1. Question and prediction.** Can the split comparison recover a planted opposing pair for each eligible strategy? Use the observed successor positions and prevalence for each label. Cluster on dialogue and hold turn number. Require fewer than two confirmations in every 100 null panels and 16 recoveries in 20 at some zero-common-effect dose.

**2. Source and size.** Class P. CaSiNo ordinary turns and saved Q62 readings. The eligibility denominator is the set of turns carrying a known annotation. Missing annotations do not count as negative labels. 4,615 annotated turns, 0 ambiguous or unaligned. 3,824 usable links for 792 speakers in 396 dialogues. The halves hold 1864 and 1960 links. Measured time 2.122 minutes.

**3. Registered quantities.**

| Label | Turns | Control | Panels | Any pair | Planted | Void | Passed | Smallest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| elicit-pref | 377 | NOTHING | 100 | 0 | 0 | 0 | False | unavailable |
| elicit-pref | 377 | ONE- | 100 | 0 | 0 | 0 | False | unavailable |
| elicit-pref | 377 | ONE+ | 100 | 0 | 0 | 0 | False | unavailable |
| elicit-pref | 377 | TWO.1 | 20 | 0 | 0 | 0 | False | unavailable |
| elicit-pref | 377 | TWO.2 | 20 | 1 | 1 | 0 | False | unavailable |
| elicit-pref | 377 | TWO.4 | 20 | 15 | 15 | 0 | False | unavailable |
| elicit-pref | 377 | TWO.4+ | 20 | 5 | 5 | 0 | False | unavailable |
| non-strategic | 1455 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| non-strategic | 1455 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| non-strategic | 1455 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| non-strategic | 1455 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| non-strategic | 1455 | TWO.2 | 20 | 5 | 5 | 0 | True | 0.4 |
| non-strategic | 1455 | TWO.4 | 20 | 20 | 20 | 0 | True | 0.4 |
| non-strategic | 1455 | TWO.4+ | 20 | 12 | 12 | 0 | True | 0.4 |
| other-need | 409 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| other-need | 409 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| other-need | 409 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| other-need | 409 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| other-need | 409 | TWO.2 | 20 | 1 | 1 | 0 | True | 0.4 |
| other-need | 409 | TWO.4 | 20 | 19 | 19 | 0 | True | 0.4 |
| other-need | 409 | TWO.4+ | 20 | 5 | 5 | 0 | True | 0.4 |
| promote-coordination | 579 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| promote-coordination | 579 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| promote-coordination | 579 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| promote-coordination | 579 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| promote-coordination | 579 | TWO.2 | 20 | 1 | 1 | 0 | True | 0.4 |
| promote-coordination | 579 | TWO.4 | 20 | 17 | 17 | 0 | True | 0.4 |
| promote-coordination | 579 | TWO.4+ | 20 | 5 | 5 | 0 | True | 0.4 |
| self-need | 964 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| self-need | 964 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| self-need | 964 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| self-need | 964 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| self-need | 964 | TWO.2 | 20 | 4 | 4 | 0 | True | 0.4 |
| self-need | 964 | TWO.4 | 20 | 20 | 20 | 0 | True | 0.4 |
| self-need | 964 | TWO.4+ | 20 | 5 | 5 | 0 | True | 0.4 |
| showing-empathy | 254 | NOTHING | 100 | 0 | 0 | 0 | False | unavailable |
| showing-empathy | 254 | ONE- | 100 | 0 | 0 | 0 | False | unavailable |
| showing-empathy | 254 | ONE+ | 100 | 0 | 0 | 0 | False | unavailable |
| showing-empathy | 254 | TWO.1 | 20 | 0 | 0 | 0 | False | unavailable |
| showing-empathy | 254 | TWO.2 | 20 | 1 | 1 | 0 | False | unavailable |
| showing-empathy | 254 | TWO.4 | 20 | 13 | 13 | 0 | False | unavailable |
| showing-empathy | 254 | TWO.4+ | 20 | 6 | 6 | 0 | False | unavailable |
| small-talk | 1054 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| small-talk | 1054 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| small-talk | 1054 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| small-talk | 1054 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| small-talk | 1054 | TWO.2 | 20 | 1 | 1 | 0 | True | 0.4 |
| small-talk | 1054 | TWO.4 | 20 | 19 | 19 | 0 | True | 0.4 |
| small-talk | 1054 | TWO.4+ | 20 | 6 | 6 | 0 | True | 0.4 |
| vouch-fair | 439 | NOTHING | 100 | 0 | 0 | 0 | True | 0.4 |
| vouch-fair | 439 | ONE- | 100 | 0 | 0 | 0 | True | 0.4 |
| vouch-fair | 439 | ONE+ | 100 | 0 | 0 | 0 | True | 0.4 |
| vouch-fair | 439 | TWO.1 | 20 | 0 | 0 | 0 | True | 0.4 |
| vouch-fair | 439 | TWO.2 | 20 | 1 | 1 | 0 | True | 0.4 |
| vouch-fair | 439 | TWO.4 | 20 | 17 | 17 | 0 | True | 0.4 |
| vouch-fair | 439 | TWO.4+ | 20 | 5 | 5 | 0 | True | 0.4 |

**4. Verdict.** **calibration.** 6 of 8 label calibrations passed.

**5. Limit.** Speakers share the dialogue and respond to one another. A speaker’s scores can reflect the other speaker’s actions. These model scores carry no human feeling label. The calibration is per strategy and supplies no family-wide guarantee. The walk-away analysis closed at 25 of the 50 required dialogues. The next-turn analysis uses a separate binding. No novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP198-cal.json](../../../docs/exchange/r42/block-116/results/TP198-cal.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_negotiation16.py](../../../scripts/w39_week42_negotiation16.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [R42-TP198-bind.md](../../../docs/exchange/r48/R42-TP198-bind.md) · [Report builder](../../../scripts/r48_reports.py)
