# R40-TP115-events · Does a factored need table transfer as well as a free table?

**1. Question and prediction.** Does a factored need table transfer as well as a free table? The factored rule should match the free rule within the prespecified margin.

**2. Source and size.** Class P. EmpatheticDialogues chat situations (CC BY-NC), Crowd-enVENT recalled events (CC BY 4.0), and recalled Hippocorpus stories (held release, no licence stated). 27 channel-by-reader cells on events.

**3. Registered quantities.**

| Reader/channel | Fit / held out | ADD | PROD | FREE | FREE minus PROD [95% interval] | PROD about as well |
| --- | --- | --- | --- | --- | --- | --- |
| B/CARE | 16739 / 4467 | 0.1608 | 0.1684 | 0.1581 | -0.0103 [-0.0179, -0.0034] | met |
| B/DISGUST | 16739 / 4467 | 0.4754 | 0.4761 | 0.4823 | 0.0062 [0.0025, 0.0098] | undecided |
| B/FEAR | 16739 / 4467 | 0.4261 | 0.4186 | 0.4288 | 0.0102 [0.0042, 0.0160] | missed |
| B/LUST | 16739 / 4467 | 0.1289 | 0.1267 | 0.1248 | -0.0019 [-0.0081, 0.0042] | undecided |
| B/PLAY | 16739 / 4467 | 0.1581 | 0.1543 | 0.1619 | 0.0076 [0.0015, 0.0136] | undecided |
| B/PRIDE | 16739 / 4467 | 0.4912 | 0.4930 | 0.4958 | 0.0028 [-0.0006, 0.0060] | undecided |
| B/RAGE | 16739 / 4467 | 0.4734 | 0.4765 | 0.4729 | -0.0036 [-0.0072, 0.0001] | met |
| B/SADNESS | 16739 / 4467 | 0.4172 | 0.3909 | 0.4089 | 0.0180 [0.0109, 0.0250] | missed |
| B/SEEKING | 16739 / 4467 | 0.2542 | 0.2625 | 0.2376 | -0.0249 [-0.0328, -0.0169] | met |
| W/CARE | 17092 / 4730 | 0.1323 | 0.1020 | 0.1255 | 0.0236 [0.0129, 0.0346] | missed |
| W/DISGUST | 17092 / 4730 | 0.4729 | 0.4754 | 0.4808 | 0.0054 [0.0018, 0.0091] | undecided |
| W/FEAR | 17092 / 4730 | 0.4004 | 0.3809 | 0.3854 | 0.0045 [-0.0021, 0.0115] | undecided |
| W/LUST | 17092 / 4730 | 0.1154 | 0.1170 | 0.1261 | 0.0091 [0.0016, 0.0167] | undecided |
| W/PLAY | 17092 / 4730 | 0.1643 | 0.1674 | 0.1690 | 0.0017 [-0.0090, 0.0121] | undecided |
| W/PRIDE | 17092 / 4730 | 0.4786 | 0.4762 | 0.4734 | -0.0028 [-0.0074, 0.0018] | met |
| W/RAGE | 17092 / 4730 | 0.4882 | 0.4897 | 0.4848 | -0.0049 [-0.0091, -0.0009] | met |
| W/SADNESS | 17092 / 4730 | 0.4234 | 0.4228 | 0.4330 | 0.0102 [0.0052, 0.0153] | missed |
| W/SEEKING | 17092 / 4730 | 0.2141 | 0.2164 | 0.2082 | -0.0082 [-0.0133, -0.0033] | met |
| agreed/CARE | 6976 / 2265 | 0.1386 | 0.0776 | 0.1432 | 0.0656 [0.0445, 0.0865] | missed |
| agreed/DISGUST | 6976 / 2265 | 0.5378 | 0.5401 | 0.5498 | 0.0097 [0.0061, 0.0135] | missed |
| agreed/FEAR | 6976 / 2265 | 0.5026 | 0.4608 | 0.4840 | 0.0232 [0.0078, 0.0383] | missed |
| agreed/LUST | 6976 / 2265 | 0.1207 | 0.1117 | 0.1182 | 0.0065 [-0.0116, 0.0252] | undecided |
| agreed/PLAY | 6976 / 2265 | 0.1337 | 0.1215 | 0.1288 | 0.0073 [-0.0072, 0.0217] | undecided |
| agreed/PRIDE | 6976 / 2265 | 0.5286 | 0.5284 | 0.5245 | -0.0038 [-0.0110, 0.0026] | met |
| agreed/RAGE | 6976 / 2265 | 0.5136 | 0.5136 | 0.5160 | 0.0023 [-0.0008, 0.0056] | undecided |
| agreed/SADNESS | 6976 / 2265 | 0.4176 | 0.4580 | 0.4644 | 0.0064 [-0.0053, 0.0175] | undecided |
| agreed/SEEKING | 6976 / 2265 | 0.2353 | 0.2301 | 0.1871 | -0.0430 [-0.0587, -0.0268] | met |

**4. Verdict.** **mixed.** PROD met the margin in 8 of 27 cells. 7 missed and 12 were undecided.

**5. Limit.** Two reader-judged timing values cannot establish a slope or a running total. Intervals hold fitted weights fixed.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP115-events.json](../../../docs/exchange/r40/block-01/results/TP115-events.json) · [w39_leg40.py](../../../scripts/w39_leg40.py) · [w39_leg40_matrix.py](../../../scripts/w39_leg40_matrix.py) · [Report builder](../../../scripts/r48_reports.py)
