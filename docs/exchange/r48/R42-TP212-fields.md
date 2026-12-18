# R42-TP212-fields · Which event questions can be used without reading respondent attributes?

**1. Question and prediction.** Which event questions can be used without reading respondent attributes? Descriptive comparison. No new threshold.

**2. Source and size.** Class P. ISEAR, retrospective reports. 7,666 reports from 1,096 people. 0.398 seconds.

**3. Registered quantities.**

| Field | Stored codes and counts | Blank | Zero | Negative |
| --- | --- | --- | --- | --- |
| CAUS | 0=1007, 1=2419, 2=1902, 3=1155, 4=1183 | 0 | 1007 | 0 |
| CON | 0=408, 1=3240, 2=2394, 3=1624 | 0 | 408 | 0 |
| COPING | 0=269, 1=1964, 2=813, 3=954, 4=1767, 5=1899 | 0 | 269 | 0 |
| EMOT | 1=1094, 2=1095, 3=1096, 4=1096, 5=1096, 6=1096, 7=1093 | 0 | 0 | 0 |
| ERGO | 0=3266, 1=1810, 2=1271, 3=905, 4=414 | 0 | 3266 | 0 |
| EXP1 | 0=6395, 1=1271 | 0 | 6395 | 0 |
| EXP10 | 0=7009, 1=657 | 0 | 7009 | 0 |
| EXP2 | 0=6319, 1=1347 | 0 | 6319 | 0 |
| EXPC | 0=449, 1=3936, 2=2297, 3=984 | 0 | 449 | 0 |
| EXPRES | 0=2301, 1=3103, 2=1511, 3=569, 4=153, 5=25, 6=4 | 0 | 2301 | 0 |
| FAIR | 0=1859, 1=2436, 2=1341, 3=2030 | 0 | 1859 | 0 |
| INTS | 0=178, 1=539, 2=2002, 3=2612, 4=2335 | 0 | 178 | 0 |
| LONG | 0=174, 1=1426, 2=943, 3=1764, 4=3359 | 0 | 174 | 0 |
| MORL | 0=2008, 1=2376, 2=1525, 3=1757 | 0 | 2008 | 0 |
| MOVE | -1=1515, 0=5083, 1=1068 | 0 | 5083 | 1515 |
| NEUTRO | 0=4573, 1=2025, 2=871, 3=197 | 0 | 4573 | 0 |
| PARAL | 0=5350, 1=1659, 2=533, 3=124 | 0 | 5350 | 0 |
| PLAN | 0=1781, 1=1497, 2=1990, 3=2398 | 0 | 1781 | 0 |
| PLEA | 0=352, 1=1248, 2=475, 3=5591 | 0 | 352 | 0 |
| RELA | 0=1655, 1=2113, 2=2460, 3=1438 | 0 | 1655 | 0 |
| SELF | 0=1345, 1=2506, 2=2154, 3=1661 | 0 | 1345 | 0 |
| TEMPER | -1=982, 0=4446, 1=731, 2=1507 | 0 | 4446 | 982 |
| TROPHO | 0=5066, 1=2189, 2=411 | 0 | 5066 | 0 |
| VERBAL | 0=4001, 1=1238, 2=1028, 3=1399 | 0 | 4001 | 0 |
| WHEN | 0=172, 1=1492, 2=1348, 3=2198, 4=2456 | 0 | 172 | 0 |

**4. Verdict.** **description.** LONG covers duration. ERGO, TROPHO and TEMPER carry bodily signs. No field unambiguously asks how much the event mattered or rates the other feelings. No ambiguous matches remained.

**5. Limit.** Indirect evidence. The original item wording is unavailable. No inference about what fired a channel. Header only for respondent and administrative fields. Full header ID, CITY, COUN, SUBJ, SEX, AGE, RELI, PRAC, FOCC, MOCC, FIEL, EMOT, WHEN, LONG, INTS, ERGO, TROPHO, TEMPER, EXPRES, MOVE, EXP1, EXP2, EXP10, PARAL, CON, EXPC, PLEA, PLAN, FAIR, CAUS, COPING, MORL, SELF, RELA, VERBAL, NEUTRO, Field1, Field3, Field2, MYKEY, SIT, STATE. SUBJ gives 1,096 linked respondents using existing anonymized keys. SIT supplies 7,666 texts. EMOT is the assigned feeling. Other tabulated fields are coded responses. Zero is missing for INTS, PLEA, EXPC, CAUS and COPING. Zero may be absence for signs. Negative codes are kept separate.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP212-fields.json](../../../docs/exchange/r42/block-125/results/TP212-fields.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45.py](../../../scripts/w39_week42_r45.py) · [armed.json](../../../docs/exchange/r42/block-125/armed.json) · [w39_week42_r45_fields.ps1](../../../scripts/w39_week42_r45_fields.ps1) · [Report builder](../../../scripts/r48_reports.py)
