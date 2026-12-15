# R42-TP171-forum · Does a second appraisal reader change the forum award forecast?

**1. Question and prediction.** Does a second appraisal reader change the forum award forecast? Compare the frozen award forecasts with length and pleasantness estimated by reader B alone and the two-reader mean. Use the source margin and the original length comparison.

**2. Source and size.** Class P. Winning Arguments direct replies and recorded awards. 26,282 replies, 1,854 writers, 25,495 paired usable replies.

**3. Registered quantities.**

| Reader | Panel | Lead | Lower 95% | Upper 95% | Corrected lead | Lower 95% | Upper 95% | Added skill | Lower 95% | Upper 95% | Corrected margin | Reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | both-32 | -0.3488521 | -0.3998977 | -0.2953741 | -0.3506153 | -0.4020628 | -0.2973567 | 0.001718016 | -0.003065752 | 0.006618713 | 0.103168 | gone |
| B | extra-32 | -0.330402 | -0.3821873 | -0.2787634 | -0.3321652 | -0.3840772 | -0.2807344 | -0.001165276 | -0.002983223 | 0.0006594777 | 0.103168 | gone |
| B | topics-32 | -0.3909462 | -0.4246959 | -0.3364495 | -0.3927094 | -0.4276632 | -0.337556 | 0.002236629 | -0.003267254 | 0.008039758 | 0.103168 | gone |
| mean | both-32 | -0.348205 | -0.3997486 | -0.2950642 | -0.3489882 | -0.4001491 | -0.2960652 | 0.001681905 | -0.003064088 | 0.006471854 | 0.103168 | gone |
| mean | extra-32 | -0.3297549 | -0.3822629 | -0.2776798 | -0.3305381 | -0.3825788 | -0.2787556 | -0.0008182305 | -0.002570093 | 0.0009827164 | 0.103168 | gone |
| mean | topics-32 | -0.3902992 | -0.424238 | -0.337413 | -0.3910823 | -0.4250096 | -0.3384743 | 0.002599288 | -0.002802871 | 0.008309314 | 0.103168 | gone |

**4. Verdict.** **second-reader check.** Length and pleasantness predicted award share better in both primary comparisons.

**5. Limit.** Both readers can share errors. Paired means require both ratings on a text. Unobserved controls receive the training-fold mean. The original calibration and length comparisons stand. This check covers whole texts only. Dialogue roles may include returning participants. Both readers use the same texts. Their signed pleasantness correlations were .69216 across replies and .74063 across writers.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP171-forum.json](../../../docs/exchange/r42/block-54/results/TP171-forum.json) · [w39_week42_second.py](../../../scripts/w39_week42_second.py) · [Report builder](../../../scripts/r48_reports.py)
