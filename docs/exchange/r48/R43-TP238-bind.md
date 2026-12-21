# R43-TP238-bind · How many writer sequences meet each minimum?

**1. Question and prediction.** How many writer sequences meet each minimum? Binding only. No outcome comparison.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Q33, Q80, Q81 and Q93 on Spark. Blog Authorship Corpus, original 852-writer panel. 391,294 messages and 138,829 blog openings.

**3. Registered quantities.**

| Source | Minimum | Writers | Messages |
| --- | --- | --- | --- |
| talk | 20 | 3862 | 289209 |
| talk | 40 | 2124 | 241356 |
| talk | 80 | 927 | 175443 |
| blogs | 20 | 852 | 138829 |
| blogs | 40 | 852 | 138829 |
| blogs | 80 | 852 | 138829 |

**4. Verdict.** **Description.** Median gaps are 20.91 hours on talk and one day on blogs. The aggregate records the minimum, quartiles, 95th percentile and maximum in hours.

**5. Limit.** Blog gaps have day precision. Equal dates do not identify an order within the day. No eight-field talk answers enter the binding. TP233 supplied the blog calendar. No installed switching linear dynamics library qualified for A7.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP238-bind.json](../../../docs/exchange/r43/dec21a/results/TP238-bind.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
