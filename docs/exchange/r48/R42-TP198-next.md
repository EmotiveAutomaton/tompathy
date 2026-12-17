# R42-TP198-next · Which readings predicted opposite changes in the same speaker’s next strategy?

**1. Question and prediction.** Which readings predicted opposite changes in the same speaker’s next strategy? Take the next ordinary turn of the same speaker without skipping missing labels. Fit one reading at a time, controlling original dialogue turn number, clustering on dialogue and comparing within speaker. Require both interval signs to repeat for a label with a passing calibration.

**2. Source and size.** Class P. CaSiNo ordinary turns and saved Q62 readings. The eligibility denominator is the set of turns carrying a known annotation. Missing annotations do not count as negative labels. 4,615 annotated turns, 0 ambiguous or unaligned. 3,824 usable links for 792 speakers in 396 dialogues. The halves hold 1864 and 1960 links.

**3. Registered quantities.**

| Label | Found | Confirmed | Calibration | Confirmed pair | Reading | Half | Slope | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| elicit-pref | 0 | 0 | False |  |  |  |  |  |  |
| non-strategic | 0 | 0 | True |  |  |  |  |  |  |
| other-need | 0 | 0 | True |  |  |  |  |  |  |
| promote-coordination | 0 | 0 | True |  |  |  |  |  |  |
| self-need | 0 | 0 | True |  |  |  |  |  |  |
| showing-empathy | 0 | 0 | False |  |  |  |  |  |  |
| small-talk | 1 | 1 | True | SHAME up / SADNESS down | SHAME | 1 | 70.79248 | 11.22236 | 130.3626 |
| small-talk | 1 | 1 | True | SHAME up / SADNESS down | SHAME | 2 | 88.50343 | 0.935994 | 176.0709 |
| small-talk | 1 | 1 | True | SHAME up / SADNESS down | SADNESS | 1 | -17.87135 | -28.91661 | -6.826081 |
| small-talk | 1 | 1 | True | SHAME up / SADNESS down | SADNESS | 2 | -14.06037 | -24.84041 | -3.280334 |
| vouch-fair | 0 | 0 | True |  |  |  |  |  |  |

**4. Verdict.** **more than one number, confirmed.** 1 strategies met both calibration and confirmation.

**5. Limit.** Speakers share the dialogue and respond to one another. A speaker’s scores can reflect the other speaker’s actions. These model scores carry no human feeling label. The calibration is per strategy and supplies no family-wide guarantee. The walk-away analysis closed at 25 of the 50 required dialogues. The next-turn analysis uses a separate binding. No novelty claim.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP198-next.json](../../../docs/exchange/r42/block-116/results/TP198-next.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md) · [w39_week42_negotiation16.py](../../../scripts/w39_week42_negotiation16.py) · [w39_week42_crossing.py](../../../scripts/w39_week42_crossing.py) · [R42-TP198-bind.md](../../../docs/exchange/r48/R42-TP198-bind.md) · [Report builder](../../../scripts/r48_reports.py)
