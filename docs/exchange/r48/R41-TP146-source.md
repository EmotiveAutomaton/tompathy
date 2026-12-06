# R41-TP146-source · Which public battles entered the two-reader pilot?

**1. Question and prediction.** Which public battles entered the two-reader pilot? Use one source in which the asker casts the vote. Freeze blind order before either reader runs.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, released revision 18c298340948c0e7f7727399fd459cca6ce0ca6f (Apache 2.0). 57,477 released battles, 300 selected by seeded hash.

**3. Registered quantities.**

| Quantity | Count |
| --- | --- |
| Released battles | 57477 |
| Selected | 300 |
| Multiple turns | 50 |
| Unusable without replacement | 1 |

**4. Verdict.** **intake verified.** Both machines received identical blinded prompts and answer sides. The pilot kept all 300 selected battles.

**5. Limit.** Models and votes stay outside the reading inputs. A complete transcript may exceed the readers’ existing context limit. Chiang et al. (2024), Chatbot Arena, report preferences from a public crowdsourced platform.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP146-source.json](../../../docs/exchange/r41/block-30/results/TP146-source.json) · [w39_week41_battles.py](../../../scripts/w39_week41_battles.py) · [Report builder](../../../scripts/r48_reports.py)
