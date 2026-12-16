# R42-TP171-chat-transfer · Does the chat reader change masked and story transfer?

**1. Question and prediction.** Does the chat reader change masked and story transfer? Keep the original ridge models, exclusions, selected needs and 2,000 whole-writer resamples. Substitute B or the paired mean for W on the training texts only. Count lower 95% bounds above zero. Masked calls retain the .0054 equivalence boundary.

**2. Source and size.** Class P. EmpatheticDialogues for training, noncommercial research. Crowd-enVENT events and recalled Hippocorpus sentences for evaluation. 24,850 training situations from 810 writers. Signed pleasantness agreement was .95164 per text and .94149 across writer means. The attached table gives each test count and interval.

**3. Registered quantities.**

| Training control | Cells | Over one | Over none | Min test texts | Max test texts | Min test writers | Max test writers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TP163-TP100-stories-B | 20 | 14 | 18 | 25889 | 25906 | 2654 | 2654 |
| TP163-TP100-stories-mean | 20 | 14 | 18 | 25889 | 25906 | 2654 | 2654 |
| TP163-TP114-b-events-B | 27 | 18 | 25 | 1993 | 4559 | 1114 | 1898 |
| TP163-TP114-b-events-mean | 27 | 17 | 25 | 1993 | 4559 | 1114 | 1898 |
| TP163-TP114-b-stories-B | 30 | 20 | 27 | 12878 | 24826 | 2576 | 2654 |
| TP163-TP114-b-stories-mean | 30 | 20 | 29 | 12878 | 24826 | 2576 | 2654 |

**4. Verdict.** **descriptive.** The masked two-source tally favored several needs on six channels with W, four with B and five with their mean. CARE, FEAR, LUST and PRIDE held across all three. None favored a single need. Without masks, both replacements favored several needs over one in 14 of 20 story comparisons.

**5. Limit.** The estimates share training texts. A change in a count is not an interval on the difference. Unmasked gains have no calibrated verdict. No full second story panel is inferred. The W comparisons use the same eligible training and test cases.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP171-chat-transfer.json](../../../docs/exchange/r42/block-80/results/TP171-chat-transfer.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-80/QUESTIONS.md) · [w39_week42_chat_transfer.py](../../../scripts/w39_week42_chat_transfer.py) · [R42-TP163-TP100-stories.md](../../../docs/exchange/r48/R42-TP163-TP100-stories.md) · [R42-TP163-TP114-b-events.md](../../../docs/exchange/r48/R42-TP163-TP114-b-events.md) · [R42-TP163-TP114-b-stories.md](../../../docs/exchange/r48/R42-TP163-TP114-b-stories.md) · [TP171-chat-transfer-cells.csv](../../../docs/exchange/r42/block-80/tables/TP171-chat-transfer-cells.csv) · [TP171-chat-transfer-calls.csv](../../../docs/exchange/r42/block-80/tables/TP171-chat-transfer-calls.csv) · [Report builder](../../../scripts/r48_reports.py)
