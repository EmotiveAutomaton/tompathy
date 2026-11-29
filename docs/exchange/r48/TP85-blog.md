# TP85-blog · Do the four outputs change order within longer accounts of loss?

**1. Question and prediction.** Do the four outputs change order within longer accounts of loss? The curator predicted SEEKING before RAGE before SADNESS. The two threads predicted RAGE before SADNESS, with one also placing FEAR first. The analyst expected no earlier SEEKING centre.

**2. Source and size.** Class P. Blog Authorship Corpus, original Q20 windows and Q31 opening-level loss judgments. 1,054 posts by 623 writers, with 8,273 windows. Reader B marked 276 loss posts. 276 had a control of the same length.

**3. Registered quantities.**

| Position or pair | Loss [95% interval] | Matched other [95% interval] | Difference [95% interval] | Valid writer draws | Link verdict |
| --- | --- | --- | --- | --- | --- |
| FEAR | 0.4631873 [0.4424166, 0.48402] | 0.4799429 [0.4654568, 0.4941485] | -0.0167556 [-0.04082904, 0.007129837] | 1783 | — |
| FEAR before SADNESS | -0.0343439 [-0.06165918, -0.008277893] | 0.0284372 [0.008384577, 0.04725867] | -0.0627811 [-0.09508613, -0.02950427] | 1783 | against |
| RAGE | 0.4639909 [0.446569, 0.4821602] | 0.487017 [0.4748006, 0.4997174] | -0.0230261 [-0.04702875, 0.0005412918] | 1783 | — |
| RAGE before FEAR | -0.0008036054 [-0.03092759, 0.02799451] | -0.007074101 [-0.02500185, 0.01223695] | 0.006270496 [-0.03029084, 0.0415196] | 1783 | unclear |
| RAGE before SADNESS | -0.0351475 [-0.05742645, -0.01264423] | 0.0213631 [0.004954441, 0.03791963] | -0.0565106 [-0.08669299, -0.02688647] | 1783 | against |
| SADNESS | 0.4288434 [0.4115255, 0.4460969] | 0.5083801 [0.4953815, 0.521075] | -0.0795367 [-0.1006056, -0.05750908] | 1783 | — |
| SEEKING | 0.5217098 [0.5039032, 0.5389542] | 0.4849981 [0.4749747, 0.4956987] | 0.03671174 [0.01781528, 0.05493397] | 1783 | — |
| SEEKING before FEAR | -0.05852249 [-0.08777453, -0.02855764] | -0.005055143 [-0.02368485, 0.01313258] | -0.05346735 [-0.08547428, -0.01877052] | 1783 | against |
| SEEKING before RAGE | -0.05771889 [-0.08372651, -0.03081338] | 0.002018958 [-0.01649514, 0.02003156] | -0.05973784 [-0.09149986, -0.0255562] | 1783 | against |
| SEEKING before SADNESS | -0.09286639 [-0.1197024, -0.06524116] | 0.02338206 [0.003574507, 0.04214296] | -0.1162484 [-0.1480258, -0.08440664] | 1783 | against |

Window counts without both groups: 18.

**4. Verdict.** **full chain missed.** SEEKING before RAGE: against. RAGE before SADNESS: against. FEAR before SADNESS: against.

**5. Limit.**

Limit: Reader B marked loss from the blog opening. There is no independent W loss label. The positions describe written order, with no measurement of elapsed life time.

**6. Withholding and release.** Aggregate window summaries and counts only.

**7. Tables and code.** [readers-tp85-blog-2026-11.json](../../../engine/validation/readers-tp85-blog-2026-11.json) · [TP85-blog.md](../../../docs/exchange/result-sheets/TP85-blog.md) · [day_order_a.py](../../../scripts/day_order_a.py) · [day_order_b.py](../../../scripts/day_order_b.py) · [Report builder](../../../scripts/r48_reports.py)
