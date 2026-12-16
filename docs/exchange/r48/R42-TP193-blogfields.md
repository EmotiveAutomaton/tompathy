# R42-TP193-blogfields · Does the blog archive include writer-supplied mood ratings?

**1. Question and prediction.** Does the blog archive include writer-supplied mood ratings? Count XML element names outside the post bodies. Treat archive entries as documents and never derive writer traits from names.

**2. Source and size.** Class P. Held Blog Authorship Corpus, XML structural fields. 19,320 XML documents and 681,288 post elements.

**3. Registered quantities.**

| Field | Count |
| --- | --- |
| blog | 19320 |
| date | 681288 |
| post | 681288 |
| Writers with 20 dated posts carrying a mood rating | 0 |
| Rated posts from those writers | 0 |

**4. Verdict.** **description.** The held structure has blog, date and post fields. No structured writer rating was found.

**5. Limit.** A writer may discuss mood in the post. No post content was scored for this inventory. TP193-drift uses reader pleasantness and cannot answer the writer-rating question.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP193-blogfields.json](../../../docs/exchange/r42/block-93/results/TP193-blogfields.json) · [w39_week42_r44_inventory.py](../../../scripts/w39_week42_r44_inventory.py) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) · [TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) · [Report builder](../../../scripts/r48_reports.py)
