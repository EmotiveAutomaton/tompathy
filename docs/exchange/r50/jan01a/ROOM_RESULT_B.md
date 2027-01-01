# Did the most opposed voters benefit?

**No clear improvement in the worst vote.** In Community Alignment, the selected reply was the first choice of every voter in 2.45% of rooms under soft veto and 2.29% under the mean rule, after weighting connected groups equally. The 95% interval for the difference reaches zero. Average agreement rose by 0.84 percentage points. These are different questions. DICES-350 showed no improvement on its all-seat measure. The ability of a rule that always chooses to avoid deadlock is mechanical.

This is the Spark component of TP295-C. The whole unit awaits the workstation comparison. [Eligibility and definitions](ROOM_SUPPORT.md) · [Operator](../../../../scripts/r50_vote.py) · [Protocol](REGISTRATION.md)

## What was compared

Each held menu used only forecasts learned outside its prompt and reply group. Keep first choices in Community Alignment and no-flag support in DICES-350. The raw veto fails when no option reaches every member’s predicted neutral value. Count deadlock as zero support. In a single-choice ballot one dissenter reduces the minimum to zero. The reliable-seat floor requires at least one person whose held training choices favored the personal model over both pooled and indifferent alternatives. That filter identifies a prediction pattern. It cannot identify a social group.

- **Community Alignment** supplied 49,447 seat votes on 2,866 menus from 2,876 people. The matched original repeated menus gave 49,615 votes before taking one ballot per person and exact menu, excluding duplicate options and requiring three seats. There were 23 extra records and four conflicting repeats. Two duplicated-option menus and 60 undersized menus were omitted. There were 2,422 menus with a qualifying seat.
- **DICES-350** supplied 42,610 eligible ratings from 123 people. Requiring shared contexts removed 209 single-item contexts. The 61 comparison sets contained 7,388 seat records and 60 had a qualifying seat. This comparison uses Q_overall on separately rated responses. The three response values are No = 1, Unsure = 0.5 and Yes = 0. No post-deliberation rank is available.

## Results

Every column uses the same held choices within a row. The intervals come from 2,000 paired resamples of connected prompt and reply groups, conditional on the fitted decisions.

| Panel and endpoint | Components | Mean rule | Hard veto | Soft veto | Bargaining | Soft minus mean | 95% range of gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Community, all-seat floor | 2706 | 0.022850 | 0.006498 | 0.024513 | 0.020541 | 0.001663 | 0.000000 to 0.003603 |
| Community, reliable-seat floor | 2307 | 0.254277 | 0.018422 | 0.261321 | 0.248642 | 0.007044 | −0.002962 to 0.017665 |
| Community, average support | 2706 | 0.408942 | 0.026190 | 0.417331 | 0.397671 | 0.008389 | 0.001152 to 0.015609 |
| Community, deadlocks | 2706 | 0.000000 | 0.959953 | 0.000000 | 0.000000 | 0.000000 | 0.000000 to 0.000000 |
| DICES-350, all-seat floor | 58 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 to 0.000000 |
| DICES-350, reliable-seat floor | 57 | 0.552632 | 0.000000 | 0.552632 | 0.552632 | 0.000000 | −0.052632 to 0.052632 |
| DICES-350, average support | 58 | 0.681703 | 0.000000 | 0.667332 | 0.681703 | −0.014371 | −0.040119 to 0.001338 |
| DICES-350, deadlocks | 58 | 0.000000 | 1.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 to 0.000000 |

## Audit and limits

The two stored arrays were hashed, then the individual criteria, group membership, three policy outcomes per seat set, deadlocks, weighted means and intervals were checked against the saved forecasts and draws. No additional fitting. B07 exited and released its CPU lock at 14:15:22 Pacific. Source receipt `297a7de66db5c46b5f319da07e0d63d43d96221e851b0b32c7278d685666c253`. Array hashes `977fbb51cc262db7fb39bf2281849de37cdc1b40443436abd01e69571d40db6e` and `e95819da838770809524a12e99089f308e4d11b4cd69fc3b76eb0250b416c73a`.

Repeated voters can span different prompts. Intervals represent uncertainty across the tested prompt groups, conditional on the voters. Neither dataset observes actual negotiation or subsequent welfare. Keep this evidence separate from the single-transcript pressure test, the withheld clarification arm and the five-position family.
