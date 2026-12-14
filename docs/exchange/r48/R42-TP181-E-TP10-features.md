# R42-TP181-E-TP10-features · Do the eight original appraisal forecasts outperform length and signed pleasantness?

**1. Question and prediction.** Do the eight original appraisal forecasts outperform length and signed pleasantness? Compare fixed forecasts with five-fold plain predictions. Use the source lead and corrected margins .063586 and .054641, 200 shuffles and 2,000 paired writer draws.

**2. Source and size.** Class P. crowd-enVent, the TP10 held-out report set. Model predictions are from the selected seed 47. 1,200 matched texts and 1,200 writers. Other reports from 567 of these writers were in training. Another 61 writers had development reports.

**3. Registered quantities.**

| Rating | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean | 0.1274798 | 0.1056007 | 0.1492915 | 0.1125301 | 0.09054506 | 0.1347654 | 0.1646722 | 0.1485252 | 0.1809041 | kept |
| goal_support | 0.01649865 | -0.02064963 | 0.0518343 | -0.00307675 | -0.04090739 | 0.03294997 | 0.06695799 | 0.04557815 | 0.08754828 | gone |
| other_responsblt | 0.4261416 | 0.3560573 | 0.4954568 | 0.4231703 | 0.3519238 | 0.494058 | 0.4275354 | 0.3620832 | 0.4914048 | kept |
| pleasantness | -0.05437437 | -0.08669478 | -0.02144179 | -0.07929399 | -0.1122457 | -0.04562094 | 0.04042609 | 0.0269544 | 0.05494675 | gone |
| self_responsblt | 0.2397874 | 0.1831903 | 0.2972857 | 0.2288397 | 0.1705184 | 0.28806 | 0.2490462 | 0.2025586 | 0.2955275 | kept |
| social_norms | 0.1413304 | 0.0928562 | 0.1900794 | 0.1296872 | 0.07984683 | 0.1794381 | 0.1488024 | 0.1071353 | 0.1904685 | kept |
| standards | 0.02938278 | -0.01348274 | 0.07358933 | 0.0124881 | -0.03140668 | 0.05757094 | 0.07966299 | 0.05479852 | 0.1036683 | undecided |
| suddenness | 0.2504868 | 0.1983702 | 0.3018554 | 0.2412344 | 0.1890448 | 0.2936591 | 0.252557 | 0.2050091 | 0.299826 | kept |
| unpleasantness | -0.02941464 | -0.06447658 | 0.007002767 | -0.05280801 | -0.08810546 | -0.01559078 | 0.05238977 | 0.03589859 | 0.0700725 | gone |

**4. Verdict.** **kept.** Corrected mean lead 0.11253 (95% interval 0.09055 to 0.13477). The original eight-rating RMSE reproduced exactly at 1.309311.

**5. Limit.** The original report split mixes familiar and new writers. The source margins were calibrated for a larger writer panel. No new channel model is admitted. TP10 tested eight observer-readable features. The registered channel-label test remains a separate miss.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-E-TP10-features.json](../../../docs/exchange/r42/block-40/results/TP181-E-TP10-features.json) · [w39_week42_topup_audit_features.py](../../../scripts/w39_week42_topup_audit_features.py) · [readers-envent-finetuned-2026-11.json](../../../engine/validation/readers-envent-finetuned-2026-11.json) · [Report builder](../../../scripts/r48_reports.py)
