# R42-TP174-pairs · Which writer-rated appraisals distinguish anger, fear and sadness in recalled events?

**1. Question and prediction.** Which writer-rated appraisals distinguish anger, fear and sadness in recalled events? Use original assigned feelings and writer ratings. Draw whole writers 2,000 times and shuffle the labels 200 times within repeated writers. Compare against the source-calibrated margins.

**2. Source and size.** Class P. Crowd-enVENT, Troiano et al. (2023). Writer-rated recalled events. 550 events per feeling. Anger and fear each have 476 writers and sadness has 493.

**3. Registered quantities.**

| First minus second | Rating or pair | Difference | Lower 95% | Upper 95% | Margin | Registered outcome |
| --- | --- | --- | --- | --- | --- | --- |
| anger-sadness | self_control | 0.3032326 | 0.181591 | 0.4181897 | 0.092023 | met |
| anger-sadness | other_responsblt\|self_control | 0.6810522 | 0.502425 | 0.8697774 | 0.136205 | met |
| fear-anger | predict_conseq | -0.1794016 | -0.303285 | -0.06236892 | 0.092023 | met |
| fear-sadness | predict_conseq | -0.1097498 | -0.2257389 | 0.003406781 | 0.092023 | could not say |

**4. Verdict.** **four registered contrasts.** Own control in anger versus sadness met. The separation by others' responsibility versus own control met. The table gives fear versus each of the other feelings and the accompanying CSVs give every descriptive rating.

**5. Limit.** The writer rated an event recalled for an assigned feeling. The paired separation of who and undo is descriptive. The calibration found a planted .2 standard-unit difference in 37 of 40 simulated datasets.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP174-pairs.json](../../../docs/exchange/r42/block-34/results/TP174-pairs.json) · [w39_week42_topup_pairs.py](../../../scripts/w39_week42_topup_pairs.py) · [R42-TP174-cal.md](../../../docs/exchange/r48/R42-TP174-cal.md) · [TP174-pairs-all-ratings.csv](../../../docs/exchange/r42/block-34/tables/TP174-pairs-all-ratings.csv) · [TP174-pairs-paired-separation.csv](../../../docs/exchange/r42/block-34/tables/TP174-pairs-paired-separation.csv) · [Report builder](../../../scripts/r48_reports.py)
