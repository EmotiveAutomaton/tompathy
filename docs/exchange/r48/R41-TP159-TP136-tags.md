# R41-TP159-TP136-tags · Does the original blog tag history outperform rotated tag directions?

**1. Question and prediction.** Does the original blog tag history outperform rotated tag directions? Compare five original statistics with 200 joint rotations of the 19 tag heads.

**2. Source and size.** Class P. Blog Authorship Corpus. 520 writers and 98,703 eligible openings.

**3. Registered quantities.**

| Statistic | Observed | Writer 95% lower | Writer 95% upper | Rotation lower | Rotation upper | Rotations | Position |
| --- | --- | --- | --- | --- | --- | --- | --- |
| adds_to_last | 0.4298233 | 0.4106163 | 0.4473741 | 0.4413045 | 0.5115656 | 200 | below |
| first_step | 0.01824506 | 0.01557598 | 0.02073477 | 0.01198922 | 0.01985664 | 200 | inside |
| growth | 0.298041 | 0.009046889 | 0.613158 | 0.03891599 | 0.6841271 | 200 | inside |
| own_minus_community | 0.3529159 | 0.3272804 | 0.3817948 | 0.2712034 | 0.3525794 | 200 | above |
| own_minus_stranger | 0.7910837 | 0.7773051 | 0.8059834 | 0.6305142 | 0.7790611 | 200 | above |

**4. Verdict.** **descriptive rotation reference.** Both own-history gains exceeded their upper rotation bounds. Against the dated community the gain was .352916 and the upper bound was .352579.

**5. Limit.** The 19 tag heads were rotated together after reproducing the original outputs on the matched tag encoder. An incomplete draw series cannot provide a band. Drift remains descriptive. The original comparison is TP136-tags.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP159-TP136-tags.json](../../../docs/exchange/r41/block-48/results/TP159-TP136-tags.json) · [w39_week41_setpoint_rotation.py](../../../scripts/w39_week41_setpoint_rotation.py) · [Report builder](../../../scripts/r48_reports.py)
