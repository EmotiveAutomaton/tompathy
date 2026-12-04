# R39-TP113-TP100-stories-tags-in · Does retaining tag directions change which story channels benefit from several need labels?

**1. Question and prediction.** Does retaining tag directions change which story channels benefit from several need labels? Compare each reader and channel with its original story disposition.

**2. Source and size.** Class P. EmpatheticDialogues (CC BY-NC 4.0, research only) and Hippocorpus V3 recalled stories. The held story release states no dataset licence. 25,910 of 49,395 story sentences were marked as changed, from 2,654 writers before reader-specific exclusions. Fit and test counts appear per row.

**3. Registered quantities.**

| Reader/channel | Fit chats | Test sentences | Test writers | Several minus none | 95% writer interval | Several minus one | 95% writer interval | Original story disposition | Current disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B/CARE | 16739 | 25889 | 2654 | 0.06133514 | [0.05164432, 0.07094243] | 0.04757949 | [0.03976245, 0.05565557] | several needs | several needs |
| B/DISGUST | 16739 | 25889 | 2654 | 0.0266128 | [0.01969709, 0.03364949] | 0.004305596 | [0.0001264996, 0.00859675] | several needs | several needs |
| B/FEAR | 16739 | 25889 | 2654 | 0.1352075 | [0.1266336, 0.1439788] | 0.03161959 | [0.02599194, 0.03741441] | several needs | several needs |
| B/LUST | 16739 | 25889 | 2654 | 0.0190875 | [0.01167718, 0.02660358] | 0.01372438 | [0.007286649, 0.02005328] | several needs | several needs |
| B/PLAY | 16739 | 25889 | 2654 | 0.004759064 | [-0.008440102, 0.01893476] | 0.02248494 | [0.01467524, 0.03014921] | several needs | no need shown |
| B/PRIDE | 16739 | 25889 | 2654 | 0.04453904 | [0.03755833, 0.05135192] | 0.0257225 | [0.02080527, 0.03039652] | several needs | several needs |
| B/RAGE | 16739 | 25889 | 2654 | 0.02087331 | [0.01646233, 0.02511446] | 0.01418744 | [0.009935968, 0.01833846] | several needs | several needs |
| B/SADNESS | 16739 | 25889 | 2654 | 0.07261013 | [0.06495768, 0.0802708] | 0.03056426 | [0.02522888, 0.0358381] | several needs | several needs |
| B/SEEKING | 16739 | 25889 | 2654 | 0.009920901 | [0.00241191, 0.0177118] | 0.001891241 | [-0.004684233, 0.008677839] | several needs | several needs |
| B/SHAME | 16739 | 25889 | 2654 | 0.003703626 | [-0.003354769, 0.01067975] | -0.001718156 | [-0.006738542, 0.003238207] | several needs | no need shown |
| W/CARE | 17092 | 25906 | 2654 | 0.0248236 | [0.01796943, 0.03160664] | 0.03331078 | [0.02597742, 0.04041967] | several needs | several needs |
| W/DISGUST | 17092 | 25906 | 2654 | 0.05730296 | [0.04925861, 0.06545758] | 0.02660021 | [0.02288772, 0.03044281] | several needs | several needs |
| W/FEAR | 17092 | 25906 | 2654 | 0.1085284 | [0.09655642, 0.1206415] | 0.006878499 | [0.002397755, 0.01149333] | several needs | several needs |
| W/LUST | 17092 | 25906 | 2654 | 0.007582039 | [0.002081196, 0.01310001] | 0.01539131 | [0.01212274, 0.01884294] | no need shown | several needs |
| W/PLAY | 17092 | 25906 | 2654 | 0.03531656 | [0.01986505, 0.05142005] | 0.03137 | [0.02546607, 0.03732066] | several needs | several needs |
| W/PRIDE | 17092 | 25906 | 2654 | 0.04366248 | [0.03679326, 0.05040888] | 0.03799771 | [0.03315476, 0.04314705] | several needs | several needs |
| W/RAGE | 17092 | 25906 | 2654 | 0.02186932 | [0.01720788, 0.02645081] | 0.01702113 | [0.01242836, 0.02146829] | several needs | several needs |
| W/SADNESS | 17092 | 25906 | 2654 | 0.06999655 | [0.06267741, 0.07704282] | 0.02056322 | [0.01628721, 0.02457574] | several needs | several needs |
| W/SEEKING | 17092 | 25906 | 2654 | 0.007708143 | [0.002833289, 0.01254866] | 0.0001950169 | [-0.002664181, 0.003161197] | several needs | several needs |
| W/SHAME | 17092 | 25906 | 2654 | 0.008455734 | [0.003317044, 0.01383032] | -0.000560418 | [-0.002924977, 0.001983986] | several needs | several needs |

Positive controls for prediction without needs — B/PRIDE passed, B/SADNESS passed, W/PRIDE passed, W/SADNESS passed.

**4. Verdict.** **descriptive.** Three of 20 reader/channel results changed. PLAY and SHAME lost the several-needs result for B, and LUST gained it for W.

**5. Limit.**

Limit: The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt. SHAME has a story head only. These sensitivity checks preserve the primary results.

**6. Withholding and release.** Only aggregate tables are released. Text, responses and participant identifiers remain private.

**7. Tables and code.** [TP113-TP100-stories-tags-in.json](../../../docs/exchange/r39/block-11/results/TP113-TP100-stories-tags-in.json) · [cpu-closure.json](../../../docs/exchange/r39/block-11/cpu-closure.json) · [w39_key_events.py](../../../scripts/w39_key_events.py) · [Report builder](../../../scripts/r48_reports.py)
