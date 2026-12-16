# R42-TP181-TP62-writer-weight · Does weighting each writer equally reverse the identification result?

**1. Question and prediction.** Does weighting each writer equally reverse the identification result? Compute a correct identification fraction per eligible writer and average those fractions. Check the original counts on both samples across 202 orientations. Use the original disjoint word groups, candidate lists, cosine rule, plain controls and 200 rotations. The last column is trained minus the rotated median.

**2. Source and size.** Class P. EmpatheticDialogues, noncommercial research. 11,594 test situations from 336 writers. Excluding assigned stems leaves 10,682 test situations from 334 writers.

**3. Registered quantities.**

| Population | Writers | Test situations | Original text weighted | Plain | Trained | Rotation low | Median | Rotation high | Gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 336 | 11594 | 0.02458168 | 0.004978927 | 0.01954418 | 0.02097399 | 0.02502381 | 0.03068016 | -0.005479627 |
| withoutAssignedStem | 334 | 10682 | 0.0254634 | 0.004235885 | 0.02204455 | 0.02029363 | 0.025381 | 0.03135261 | -0.00333645 |

**4. Verdict.** **exploratory.** Writer-weighted accuracy was 1.95% against a median of 2.50%. Excluding the assigned stem gave 2.20% against 2.54%. Both gaps stayed negative.

**5. Limit.** This is a weighting check on fixed profiles. Rotation ranges describe directions and give no sampling interval for new writers. The original text-weighted comparison was also below the rotated median in both samples.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP181-TP62-writer-weight.json](../../../docs/exchange/r42/block-89/results/TP181-TP62-writer-weight.json) · [DEC15_WRITER_WEIGHTING.md](../../../docs/exchange/r42/DEC15_WRITER_WEIGHTING.md) · [R42-TP181-TP62.md](../../../docs/exchange/r48/R42-TP181-TP62.md) · [w39_week42_writer_weight.py](../../../scripts/w39_week42_writer_weight.py) · [Report builder](../../../scripts/r48_reports.py)
