# R43-TP243-lines · How much do the recall comparisons depend on line breaks?

**1. Question and prediction.** How much do the recall comparisons depend on line breaks? Exploratory. No registered judgment changes.

**2. Source and size.** Class P. Crowd-enVENT (CC BY 4.0) and ISEAR (noncommercial research). Author labels, original cleaning and paired writers. Anger and fear minus joy and sadness. 6,600 and 7,666 source reports respectively. Intervals use 2,000 whole-writer resamples, separately by source. Join retained lines with one space and preserve punctuation. Word totals matched in every included report. Opening contrasts weight writers equally. Full-report contrasts retain the writer and log word controls.

**3. Registered quantities.**

| Source | After joining lines | Writers | Reports | Difference [95% interval] |
| --- | --- | --- | --- | --- |
| Crowd-enVENT | Opening break share | 61 | 180 | -0.0516 [-0.1771, 0.0705] |
| Crowd-enVENT | First segment capped at 20 | 61 | 180 | 0.4514 [-0.5623, 1.5224] |
| Crowd-enVENT | Words per sentence | 247 | 793 | -0.2786 [-0.9043, 0.3661] |
| Crowd-enVENT | Length by position | Withheld | — | Insufficient support |
| ISEAR | Opening break share | 572 | 1810 | -0.0420 [-0.0892, 0.0052] |
| ISEAR | First segment capped at 20 | 572 | 1810 | 0.8129 [0.3409, 1.2815] |
| ISEAR | Words per sentence | 1096 | 4381 | 0.1869 [-0.1445, 0.5171] |
| ISEAR | Length by position | 36 | 87 | 0.0296 [-0.2499, 0.2943] |

**4. Verdict.** **Description.** The ISEAR early-break share across eligible reports fell from 100% to 52.32%, while Crowd-enVENT stayed at 43.33%. The ISEAR words-per-sentence estimate changed from −0.127 to +0.187. Both intervals included zero. The slope comparison retained only 36 of 299 paired writers.

**5. Limit.** Newlines can be intentional. Joining also changes which reports have four sentences for the slope comparison. The sources and labels differ from the talk replies. Reported memories cannot establish writing speed, attention or feelings at the time of writing. TP243-opening saturated in ISEAR. The original reports and withheld punctuation components are preserved. [Local design](../r43/dec21a/SENSITIVITY_2026-12-22.md).

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP243-lines.json](../../../docs/exchange/r43/dec21a/results/TP243-lines.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
