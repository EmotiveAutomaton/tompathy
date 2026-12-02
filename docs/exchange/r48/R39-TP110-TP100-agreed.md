# R39-TP110-TP100-agreed · Does the chat-trained need rule transfer on events where B and W agree?

**1. Question and prediction.** Does the chat-trained need rule transfer on events where B and W agree? Compare each disposition with the original B and W results.

**2. Source and size.** Class P. EmpatheticDialogues (CC BY-NC 4.0, research only) and Crowd-enVENT (CC BY 4.0). 6,976 agreed chat reports and 2,265 agreed events, before channel-specific exclusions.

**3. Registered quantities.**

- agreed/CARE: several minus none 0.1075 [0.0847, 0.1293], several minus one 0.1065 [0.0841, 0.1280]. several needs.
- agreed/DISGUST: several minus none 0.1113 [0.0888, 0.1341], several minus one 0.0510 [0.0355, 0.0676]. several needs.
- agreed/FEAR: several minus none 0.1283 [0.1034, 0.1540], several minus one 0.0001 [-0.0114, 0.0125]. several needs.
- agreed/LUST: several minus none 0.0704 [0.0509, 0.0905], several minus one 0.0657 [0.0488, 0.0838]. several needs.
- agreed/PLAY: several minus none 0.0777 [0.0535, 0.1034], several minus one 0.0295 [0.0148, 0.0440]. several needs.
- agreed/PRIDE: several minus none 0.0826 [0.0620, 0.1038], several minus one 0.0278 [0.0185, 0.0377]. several needs.
- agreed/RAGE: several minus none 0.0130 [-0.0031, 0.0294], several minus one 0.0045 [-0.0102, 0.0190]. undecided.
- agreed/SADNESS: several minus none -0.0542 [-0.0823, -0.0267], several minus one -0.0541 [-0.0691, -0.0386]. no need shown.
- agreed/SEEKING: several minus none 0.0487 [0.0293, 0.0683], several minus one 0.0303 [0.0151, 0.0461]. several needs.

| Channel | Agreed | Primary B | Primary W |
| --- | --- | --- | --- |
| CARE | several needs | several needs | several needs |
| DISGUST | several needs | several needs | several needs |
| FEAR | several needs | several needs | several needs |
| LUST | several needs | several needs | several needs |
| PLAY | several needs | several needs | several needs |
| PRIDE | several needs | several needs | several needs |
| RAGE | undecided | no need shown | several needs |
| SADNESS | no need shown | no need shown | several needs |
| SEEKING | several needs | several needs | several needs |

**4. Verdict.** **descriptive.** Seven channels retained a several-needs result. RAGE was undecided and SADNESS showed no need gain.

**5. Limit.**

Limit: The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt.

**6. Withholding and release.** Only aggregate tables are released. Text, responses and participant identifiers remain private.

**7. Tables and code.** [TP110-TP100-agreed.json](../../../docs/exchange/r39/block-08/results/TP110-TP100-agreed.json) · [closure.json](../../../docs/exchange/r39/block-08/closure.json) · [Report builder](../../../scripts/r48_reports.py)
