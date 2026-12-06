# R40-TP128-blog-plain · Do blog authors' feature slopes predict their held-out openings?

**1. Question and prediction.** Do blog authors' feature slopes predict their held-out openings? The pooled personal slopes do not beat group slopes and no dial repeats at .5.

**2. Source and size.** Class P. Blog Authorship Corpus, saved B feature ratings and frozen channel heads. 207,306 openings from 852 authors. Each author supplied at least 100 valid readings.

**3. Registered quantities.**

| Channel | Held-out writers | Gain | Lower | Upper | Pooled verdict | Repeat writers | Corrected repeat | Lower | Upper | Dial verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FEAR | 852 | 0.0028 | 0.0020 | 0.0036 | met | 852 | 0.5419 | 0.4700 | 0.6013 | undecided |
| PRIDE | 852 | 0.0021 | 0.0014 | 0.0027 | met | 852 | 0.5140 | 0.4382 | 0.5801 | undecided |
| RAGE | 852 | 0.0019 | 0.0014 | 0.0025 | met | 852 | 0.4784 | 0.3959 | 0.5480 | undecided |
| SADNESS | 852 | 0.0050 | 0.0037 | 0.0063 | met | 852 | 0.6284 | 0.5730 | 0.6764 | met |
| SEEKING | 852 | 0.0040 | 0.0030 | 0.0050 | met | 852 | 0.5983 | 0.5365 | 0.6532 | met |

**4. Verdict.** **unadjusted component.** These are the original-head estimates before topic adjustment and rotation.

**5. Limit.** The events are a reader's marks and the feelings are a head's readings of the same words. A repeat shows something of the author persists and does not say it is how she reacts.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP128-blog-plain.json](../../../docs/exchange/r40/r41-block-37/results/TP128-blog-plain.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_blog_features.py](../../../scripts/w39_leg40_blog_features.py) · [w39_leg40_blog_slopes.py](../../../scripts/w39_leg40_blog_slopes.py) · [Report builder](../../../scripts/r48_reports.py)
