# R49-TP287-infoloss-audit · How much signal remains after removing word and vowel cues?

**1. Question and registration.** How much signal remains after removing word and vowel cues? Compare earlier layers with upper-layer removal, upper plus formant removal and within-clip innovation.

**2. Sample and exclusions.** CREMA-D, SUBESCO, TESS and the eligible Seamless subset. See [the protocols and credits](../r49/dec30a/SCRUB.md). 7,404 and 6,996 studio clips, 72,878 voice-only votes and 2,400 TESS clips per transfer. Missing complete formant triples in 0 CREMA-D and 0 SUBESCO inputs. External TESS transfers cover two speakers and 200 words.

**3. Calibration.** Verified temporal file chain. Hold out actors and compare script overlap. Use 2,000 paired actor or target word draws on fixed predictions.

**4. Result.** **Description.** Paired log gains use equal cluster weights. Accuracy and log scores use individual clips. Partner timing used 4,982 closed-context rows from 26 components and excluded 7,462 rows. Mean log scores for word counts, raw, upper, full and innovation were -0.5797, -0.6091, -0.5950, -0.6011, -0.5967. The corresponding four gains over word counts, with 95% component intervals, were -0.1276 [-0.2735, -0.0214], -0.1050 [-0.2445, -0.0050], -0.1085 [-0.2422, -0.0126], -0.0616 [-0.1188, -0.0048].

| Evaluation | Clips | Input | Accuracy | Log score | Voice log score | Log gain over raw [95%] |
| --- | --- | --- | --- | --- | --- | --- |
| CREMA-D to same script | 7404 | raw | 0.7022 | -0.8747 | -1.8616 | Reference |
| CREMA-D to same script | 7404 | upper | 0.4456 | -1.4460 | -1.8602 | -0.5712 [-0.5991, -0.5416] |
| CREMA-D to same script | 7404 | full | 0.3851 | -1.5614 | -1.8675 | -0.6867 [-0.7152, -0.6584] |
| CREMA-D to same script | 7404 | innovation | 0.6578 | -0.9848 | -1.8163 | -0.1101 [-0.1284, -0.0929] |
| CREMA-D to held script | 7404 | raw | 0.6249 | -1.0413 | -1.8880 | Reference |
| CREMA-D to held script | 7404 | upper | 0.3844 | -1.5519 | -1.9171 | -0.5108 [-0.5428, -0.4757] |
| CREMA-D to held script | 7404 | full | 0.3275 | -1.6615 | -1.9309 | -0.6205 [-0.6501, -0.5887] |
| CREMA-D to held script | 7404 | innovation | 0.5563 | -1.1834 | -1.8864 | -0.1423 [-0.1611, -0.1223] |
| CREMA-D to TESS | 2400 | raw | 0.4246 | -1.5827 | Unavailable | Reference |
| CREMA-D to TESS | 2400 | upper | 0.2621 | -2.4561 | Unavailable | -0.8735 [-0.9093, -0.8384] |
| CREMA-D to TESS | 2400 | full | 0.2058 | -1.9642 | Unavailable | -0.3816 [-0.4114, -0.3524] |
| CREMA-D to TESS | 2400 | innovation | 0.2504 | -2.2241 | Unavailable | -0.6415 [-0.6762, -0.6057] |
| SUBESCO to same script | 6996 | raw | 0.6652 | -1.0062 | Unavailable | Reference |
| SUBESCO to same script | 6996 | upper | 0.3982 | -1.6074 | Unavailable | -0.6012 [-0.6669, -0.5380] |
| SUBESCO to same script | 6996 | full | 0.3654 | -1.6897 | Unavailable | -0.6835 [-0.7573, -0.6130] |
| SUBESCO to same script | 6996 | innovation | 0.6192 | -1.1136 | Unavailable | -0.1074 [-0.1460, -0.0702] |
| SUBESCO to held script | 6996 | raw | 0.5946 | -1.1309 | Unavailable | Reference |
| SUBESCO to held script | 6996 | upper | 0.3626 | -1.6972 | Unavailable | -0.5663 [-0.6360, -0.4933] |
| SUBESCO to held script | 6996 | full | 0.3279 | -1.7705 | Unavailable | -0.6396 [-0.7187, -0.5594] |
| SUBESCO to held script | 6996 | innovation | 0.5499 | -1.2504 | Unavailable | -0.1196 [-0.1587, -0.0791] |
| SUBESCO to TESS | 2400 | raw | 0.1775 | -2.5769 | Unavailable | Reference |
| SUBESCO to TESS | 2400 | upper | 0.1892 | -3.5109 | Unavailable | -0.9340 [-0.9755, -0.8910] |
| SUBESCO to TESS | 2400 | full | 0.1913 | -3.2170 | Unavailable | -0.6401 [-0.6865, -0.5943] |
| SUBESCO to TESS | 2400 | innovation | 0.1404 | -3.0791 | Unavailable | -0.5022 [-0.5565, -0.4480] |

**5. Competing explanations.** A smaller repeated-sentence gap could reflect loss of expression. The listener votes address a different target from the intended category.

**6. Engine decision.** Keep fusion open pending the separate speech geometry and partner checks.

**7. Scope.** Four offline representations. No dual-stream prediction, live timing claim or primary decision.

[TP287-infoloss-audit.json](../../../docs/exchange/r49/dec30a/results/TP287-infoloss-audit.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
