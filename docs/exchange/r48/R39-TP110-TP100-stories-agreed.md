# R39-TP110-TP100-stories-agreed · Does reader agreement change which story channels benefit from several need labels?

**1. Question and prediction.** Does reader agreement change which story channels benefit from several need labels? Compare with both original readers. Require agreement on chat timing, need and direction, and on story need and direction. Retain Q30’s story timing.

**2. Source and size.** Class P. EmpatheticDialogues (CC BY-NC 4.0, research only) and Hippocorpus V3 recalled stories. The held story release states no dataset licence. 25,910 of 49,395 story sentences were marked as changed, from 2,654 writers before reader-specific exclusions. Fit and test counts appear per row.

**3. Registered quantities.**

| Reader/channel | Fit chats | Test sentences | Test writers | Several minus none | 95% writer interval | Several minus one | 95% writer interval | Original story disposition | Current disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| agreed/CARE | 6976 | 15756 | 2615 | 0.0917598 | [0.08008797, 0.1038609] | 0.08963668 | [0.07821576, 0.1013137] | B: several needs, W: several needs | several needs |
| agreed/DISGUST | 6976 | 15756 | 2615 | 0.0225735 | [0.01395875, 0.03192724] | 0.003902555 | [-0.002139139, 0.01023135] | B: several needs, W: several needs | several needs |
| agreed/FEAR | 6976 | 15756 | 2615 | 0.1390067 | [0.1257091, 0.1516635] | 0.01256933 | [0.00698504, 0.01840541] | B: several needs, W: several needs | several needs |
| agreed/LUST | 6976 | 15756 | 2615 | -0.0004996923 | [-0.00932313, 0.008562884] | 0.02677495 | [0.02061693, 0.03368983] | B: several needs, W: no need shown | no need shown |
| agreed/PLAY | 6976 | 15756 | 2615 | 0.01565322 | [0.00802105, 0.02367467] | 0.01149102 | [0.005490076, 0.01746238] | B: several needs, W: several needs | several needs |
| agreed/PRIDE | 6976 | 15756 | 2615 | 0.03067492 | [0.02297878, 0.03859989] | 0.008253984 | [0.004267623, 0.01232389] | B: several needs, W: several needs | several needs |
| agreed/RAGE | 6976 | 15756 | 2615 | 0.02394862 | [0.01828968, 0.0292725] | 0.02078914 | [0.01627007, 0.02556851] | B: several needs, W: several needs | several needs |
| agreed/SADNESS | 6976 | 15756 | 2615 | 0.004816021 | [-0.00819163, 0.01844565] | -0.04070346 | [-0.04849633, -0.03267516] | B: several needs, W: several needs | no need shown |
| agreed/SEEKING | 6976 | 15756 | 2615 | 0.03020064 | [0.02106492, 0.03910188] | -0.002486215 | [-0.007283505, 0.002323343] | B: several needs, W: several needs | several needs |
| agreed/SHAME | 6976 | 15756 | 2615 | 0.008675005 | [0.002181921, 0.01520928] | 0.005735278 | [-0.001427922, 0.01310971] | B: several needs, W: several needs | several needs |

Positive controls for prediction without needs — agreed/PRIDE passed, agreed/SADNESS passed.

**4. Verdict.** **descriptive.** Two of ten channels changed against at least one original reader. SADNESS lost the several-needs result for both readers, and LUST lost it for B.

**5. Limit.**

Limit: The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt. SHAME has a story head only. These sensitivity checks preserve the primary results.

**6. Withholding and release.** Only aggregate tables are released. Text, responses and participant identifiers remain private.

**7. Tables and code.** [TP110-TP100-stories-agreed.json](../../../docs/exchange/r39/block-11/results/TP110-TP100-stories-agreed.json) · [cpu-closure.json](../../../docs/exchange/r39/block-11/cpu-closure.json) · [w39_key_events.py](../../../scripts/w39_key_events.py) · [Report builder](../../../scripts/r48_reports.py)
