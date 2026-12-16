# R42-TP181-TP48-paired · Does changing the tone reader affect discrimination of proud from joyful or excited?

**1. Question and prediction.** Does changing the tone reader affect discrimination of proud from joyful or excited? Adjust the original PRIDE score in five writer-disjoint folds for log word count and B tone or the paired mean. Compare each area under the ROC curve with .70. Separately report ordinary and reliability-corrected prediction versus the plain controls. Both use 2,000 whole-writer draws.

**2. Source and size.** Class P. EmpatheticDialogues, noncommercial research. Reader agreement uses 24,850 situations from 810 writers. Each pair is limited to its two assigned labels.

**3. Registered quantities.**

| Control | Other word | Rows | Writers | Adjusted AUC | Lower 95% | Upper 95% | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Adds | Lower 95% | Upper 95% | Lead / 200 | Corrected / 200 | Adds / 200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | excited | 1805 | 324 | 0.8726634 | 0.8500833 | 0.8936341 | 0.639883 | 0.5939859 | 0.677697 | 0.639883 | 0.5939769 | 0.6776543 | 0.6425028 | 0.5953673 | 0.6796704 | 1 | 1 | 0 |
| B | joyful | 1637 | 321 | 0.8167483 | 0.790884 | 0.8427407 | 0.5386758 | 0.4919439 | 0.5841378 | 0.5386758 | 0.4919439 | 0.5841378 | 0.5413849 | 0.4964627 | 0.5843952 | 2 | 2 | 0 |
| mean | excited | 1805 | 324 | 0.8726818 | 0.8495531 | 0.8935912 | 0.639883 | 0.594241 | 0.6776543 | 0.639883 | 0.594241 | 0.6776543 | 0.6427113 | 0.5962754 | 0.6801881 | 1 | 1 | 0 |
| mean | joyful | 1637 | 321 | 0.8158031 | 0.7894332 | 0.8418791 | 0.5386758 | 0.4919439 | 0.5841378 | 0.5386758 | 0.4919439 | 0.5841378 | 0.5387587 | 0.4905149 | 0.5831648 | 2 | 2 | 0 |

**4. Verdict.** **kept.** Adjusted AUCs against joyful were .81675 with B and .81580 with the mean. Against excited both were .8727. All four lower bounds cleared .70.

**5. Limit.** These comparisons discriminate assigned feeling words. They cannot identify an individual’s private experience. Predictive increments are descriptive. The W analysis gave .8132 against joyful and .8712 against excited. The two replacements preserve that ordering.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP48-paired.json](../../../docs/exchange/r42/block-84/results/TP181-TP48-paired.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-84/QUESTIONS.md) · [w39_week42_pride_pairs.py](../../../scripts/w39_week42_pride_pairs.py) · [R42-TP181-TP48-W.md](../../../docs/exchange/r48/R42-TP181-TP48-W.md) · [Report builder](../../../scripts/r48_reports.py)
