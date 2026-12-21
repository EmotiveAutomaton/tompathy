# R43-TP237-tempo · Does sentence length fall after an unpleasant reply?

**1. Question and prediction.** Does sentence length fall after an unpleasant reply? Fewer words per sentence in the next message.

**2. Source and size.** Class P. Wikipedia Talk Corpus via ConvoKit, CC BY-SA 4.0. Q33, Q80, Q81 and Q93 on Spark. Writer means removed, index and reply sentence lengths and log hours held. 95% limits from 2,000 whole-writer resamples. Separate and common refer to the coefficient on reply length across the three gap bands.

**3. Registered quantities.**

| Comparison | Incidents | Writers | Estimate | Lower | Upper |
| --- | --- | --- | --- | --- | --- |
| Primary | 18775 | 2526 | 0.6270821 | 0.3824345 | 0.8758319 |
| separate <1h | 18775 | 2526 | 0.7787975 | 0.4234881 | 1.128296 |
| separate 1–24h | 18775 | 2526 | 0.7434988 | 0.326045 | 1.165731 |
| separate >24h | 18775 | 2526 | 0.08412703 | -0.4329671 | 0.5691613 |
| separate short minus long | 18775 | 2526 | 0.6946704 | 0.06223757 | 1.331554 |
| common <1h | 18775 | 2526 | 0.856086 | 0.5019797 | 1.21055 |
| common 1–24h | 18775 | 2526 | 0.7310217 | 0.3265252 | 1.136131 |
| common >24h | 18775 | 2526 | -0.1437812 | -0.6346719 | 0.3283443 |
| common short minus long | 18775 | 2526 | 0.9998672 | 0.369382 | 1.64517 |
| Direct | 8686 | 1663 | 0.9482286 | 0.5895776 | 1.320936 |
| Other | 8853 | 1436 | 0.3520424 | -0.006031378 | 0.6970681 |
| Also hold total length | 18775 | 2526 | 0.1342221 | -0.0637524 | 0.3275885 |

**4. Verdict.** **Against.** It rose in both writer halves (+.556 and +.702). Tail share 1. The gap-specific mirroring fit puts the short minus long contrast above zero. The registered fading criterion fails. No display change.

**5. Limit.** An unpleasant reply is a model rating. The speaker chooses whom to answer. Matching length does not match tone. One editor community, seven days. TP208 and TP236 used high-RAGE triples. Neither measured unrestricted incidents or the present tempo contrast.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP237-tempo.json](../../../docs/exchange/r43/dec21a/results/TP237-tempo.json) · [REGISTRATION.md](../../../docs/exchange/r43/dec21a/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
