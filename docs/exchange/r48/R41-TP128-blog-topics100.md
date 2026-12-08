# R41-TP128-blog-topics100 · Do the original channel slope comparisons survive holding 100 topics fixed?

**1. Question and prediction.** Do the original channel slope comparisons survive holding 100 topics fixed? Reproduce TP80’s two writer-held topic fits, subtract training topic means and repeat the five original slope fits.

**2. Source and size.** Class P. Blog Authorship Corpus with Q24 pleasantness minus unpleasantness and original channel heads. 207,306 openings from 852 eligible writers. Topic fits retain all 372,842 original opening occurrences.

**3. Registered quantities.**

| Channel | Measure | Estimate | 95% interval | Verdict |
| --- | --- | --- | --- | --- |
| FEAR | pooled | 0.001003 | 0.000586 to 0.001460 | met |
| FEAR | dial | 0.404055 | 0.313424 to 0.477031 | missed |
| PRIDE | pooled | 0.001127 | 0.000699 to 0.001581 | met |
| PRIDE | dial | 0.418235 | 0.328459 to 0.493762 | missed |
| RAGE | pooled | 0.000569 | 0.000336 to 0.000816 | met |
| RAGE | dial | 0.356571 | 0.261214 to 0.437278 | missed |
| SADNESS | pooled | 0.001474 | 0.000839 to 0.002142 | met |
| SADNESS | dial | 0.44412 | 0.361881 to 0.515618 | undecided |
| SEEKING | pooled | 0.001064 | 0.000597 to 0.001544 | met |
| SEEKING | dial | 0.397332 | 0.300911 to 0.473852 | missed |

**4. Verdict.** **mixed.** All five pooled slope gains remained above zero. Four stepped-up repeat intervals missed .5 and SADNESS was undecided.

**5. Limit.** TP80 subtracts each held opening's topic mean fitted on other authors. The original reader-marked event is fixed. Topic-specific writing by a single writer cannot be separated from that writer. Original TP105(b) unadjusted estimates and TP80 trained topic subtraction.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP128-blog-topics100.json](../../../docs/exchange/r41/block-73/results/TP128-blog-topics100.json) · [w39_week41_blog_topics.py](../../../scripts/w39_week41_blog_topics.py) · [day_topic.py](../../../scripts/day_topic.py) · [Report builder](../../../scripts/r48_reports.py)
