# R42-TP211-passages · Which passages are reserved for the layer check?

**1. Question and prediction.** Which passages are reserved for the layer check? Keep eleven original first-person variants of each setting together. Sort the settings by the registered SHA-256 key, fit on the first 40 and withhold the last 20.

**2. Source and size.** Class P. Purpose-written lines. No dataset, original conversation or participant answer contributed a passage. 60 settings, 11 labels and 660 distinct sentences. The two partitions share no setting keys.

**3. Registered quantities.**

| Label | Fit | Held | Total |
| --- | --- | --- | --- |
| RAGE | 40 | 20 | 60 |
| FEAR | 40 | 20 | 60 |
| SADNESS | 40 | 20 | 60 |
| SHAME | 40 | 20 | 60 |
| CARE | 40 | 20 | 60 |
| SEEKING | 40 | 20 | 60 |
| neutral | 40 | 20 | 60 |
| pleasant | 40 | 20 | 60 |
| unpleasant | 40 | 20 | 60 |
| stirred | 40 | 20 | 60 |
| calm | 40 | 20 | 60 |
| All | 440 | 220 | 660 |

**4. Verdict.** **description.** The split reserves 220 sentences from 20 whole settings.

**5. Limit.** Similar phrasing across settings may still help a reader. No accuracy, internal ranking or model behavior was measured. These are constructed text fixtures. The model would receive only a sentence, without the scene key or label. No ledger row.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP211-passages.json](../../../docs/exchange/r42/block-216/results/TP211-passages.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [TP211-passages.tsv](../../../docs/exchange/r42/block-216/TP211-passages.tsv) · [TP211-split.json](../../../docs/exchange/r42/block-216/TP211-split.json) · [README.md](../../../docs/exchange/r42/block-216/README.md) · [w39_week42_tp211.py](../../../scripts/w39_week42_tp211.py) · [test_w39_week42_tp211.py](../../../scripts/test_w39_week42_tp211.py) · [Report builder](../../../scripts/r48_reports.py)
