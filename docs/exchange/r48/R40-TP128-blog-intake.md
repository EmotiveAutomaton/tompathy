# R40-TP128-blog-intake · How many blog authors supplied at least 100 valid feature readings?

**1. Question and prediction.** How many blog authors supplied at least 100 valid feature readings? Bind all four saved segments to the original author and opening order before counting.

**2. Source and size.** Class P. Blog Authorship Corpus. The saved reader B feature answers are used in place. 5,426 authors with 372,842 opening records.

**3. Registered quantities.**

| Coverage | Count |
| --- | --- |
| authors | 5426 |
| datedEligibleRowsInCappedOrder | 138829 |
| eligibleAuthors | 852 |
| eligibleAuthorsWithCompleteCappedOrder | 518 |
| eligibleRows | 207306 |
| rows | 372842 |
| valid | 372824 |

**4. Verdict.** **coverage.** 852 authors supplied at least 100 valid openings.

**5. Limit.** Coverage counts only. The Q45 chronological file keeps at most 200 openings per author. TP105(b) still needs its full parity order, 100-topic adjustment and rotated comparisons.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP128-blog-intake.json](../../../docs/exchange/r40/block-38/results/TP128-blog-intake.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_blog_features.py](../../../scripts/w39_leg40_blog_features.py) · [Report builder](../../../scripts/r48_reports.py)
