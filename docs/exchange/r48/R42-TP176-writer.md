# R42-TP176-writer · Does the text predict writers’ own appraisals better than other people’s appraisals?

**1. Question and prediction.** Does the text predict writers’ own appraisals better than other people’s appraisals? Refit 16 topics and tags inside five writer folds. Compare each rating with log words and signed pleasantness. Report the operator word separately from the tests against the calibrated effect sizes. Use 2,000 whole-writer draws and 200 shuffles.

**2. Source and size.** Class P. crowd-enVent recalled events. The two targets are the writer’s rating and the average of five independent human ratings. 1,200 events by 1,200 writers. Each of the 22 ratings has 1,200 observations per target.

**3. Registered quantities.**

| Appraisal | Target | Corrected lead | Lower 95% | Upper 95% | Corrected margin | Word | Corrected at margin | Added at margin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| accept_conseq | writer | -0.04010837 | -0.109173 | 0.02968135 | 0.056436 | gone | missed | undecided |
| attention | writer | 0.1286084 | 0.0514415 | 0.1767051 | 0.056436 | kept | met | met |
| chance_control | writer | 0.121594 | 0.0464525 | 0.1952393 | 0.056436 | kept | met | met |
| chance_responsblt | writer | 0.1599564 | 0.09394027 | 0.2295495 | 0.056436 | kept | met | met |
| effort | writer | 0.004283555 | -0.06615863 | 0.0725825 | 0.056436 | undecided | undecided | met |
| familiarity | writer | 0.2597724 | 0.1887982 | 0.3220641 | 0.056436 | kept | met | met |
| goal_relevance | writer | 0.3435953 | 0.2693417 | 0.388732 | 0.056436 | kept | met | met |
| goal_support | writer | -0.2272581 | -0.2821629 | -0.1703876 | 0.056436 | gone | missed | missed |
| intensity | writer | 0.1672358 | 0.09196774 | 0.2386698 | 0.056436 | kept | met | met |
| not_consider | writer | -0.281439 | -0.3403934 | -0.2268284 | 0.056436 | gone | missed | missed |
| other_control | writer | 0.1946119 | 0.1143788 | 0.25084 | 0.056436 | kept | met | met |
| other_responsblt | writer | 0.311941 | 0.2377327 | 0.3794984 | 0.056436 | kept | met | met |
| pleasantness | writer | -0.3252235 | -0.3759038 | -0.2750771 | 0.056436 | gone | missed | missed |
| predict_conseq | writer | 0.06335431 | -0.004172871 | 0.128342 | 0.056436 | undecided | undecided | met |
| predict_event | writer | 0.09894831 | 0.02826953 | 0.1736006 | 0.056436 | kept | met | met |
| self_control | writer | 0.01963707 | -0.04674692 | 0.08674526 | 0.056436 | undecided | undecided | met |
| self_responsblt | writer | 0.05046118 | -0.01410189 | 0.1151736 | 0.056436 | undecided | undecided | met |
| social_norms | writer | -0.01646855 | -0.07738731 | 0.04371118 | 0.056436 | gone | missed | met |
| standards | writer | -0.2098989 | -0.2695003 | -0.1512065 | 0.056436 | gone | missed | met |
| suddenness | writer | 0.03487103 | -0.02985308 | 0.100415 | 0.056436 | undecided | undecided | met |
| unpleasantness | writer | -0.2978247 | -0.353191 | -0.2450456 | 0.056436 | gone | missed | void |
| urgency | writer | 0.1080731 | 0.03308552 | 0.1825195 | 0.056436 | kept | met | met |

**4. Verdict.** **writer and reader comparison.** The operator kept 10 of 22 corrected leads for the writer. 10 met the separate corrected size margin.

**5. Limit.** Averaging five human judgments can raise reliability. Counts of retained leads do not measure privileged access to an individual or agreement with a specific emotion. TP176-cal set the three margins. TP160-events supplied the combined panel. The linked table includes ordinary lead and added skill with intervals and all three margins.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP176-writer.json](../../../docs/exchange/r42/block-40/results/TP176-writer.json) · [w39_week42_topup_writer.py](../../../scripts/w39_week42_topup_writer.py) · [R42-TP176-cal.md](../../../docs/exchange/r48/R42-TP176-cal.md) · [TP176-writer-appraisals.csv](../../../docs/exchange/r42/block-40/tables/TP176-writer-appraisals.csv) · [Report builder](../../../scripts/r48_reports.py)
