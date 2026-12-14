# R42-TP176-count-halves · Which side keeps more appraisal ratings in each writer half?

**1. Question and prediction.** Which side keeps more appraisal ratings in each writer half? Keep the five fold assignments and their original out-of-fold topic features, fixed tags, plain controls, full-source agreement and margins. Fit each target within each half only. Original topics were built without that fold’s writers and may use the other half’s unlabelled texts. Use all 22 outcomes, 2,000 person draws, 200 shuffles and seed zero. Save each arm before starting the next.

**2. Source and size.** Class P. Crowd-enVENT recalled events (CC BY 4.0). The original 1,200 matched writers. Sort the salted writer keys by SHA-256 of R42:half: and the key. Two groups of 600.

**3. Registered quantities.**

| Half | Writers | Retained writer ratings | Retained observer ratings | Difference |
| --- | --- | --- | --- | --- |
| 0 | 600 | 8 | 8 | 0 |
| 1 | 600 | 9 | 9 | 0 |

**4. Verdict.** **exploratory.** Both halves tied, eight ratings apiece in the first and nine apiece in the second. The full count was ten for the writers and nine for the observers.

**5. Limit.** Report the retained count for each target and the signed count difference in each half. Opposite signs or ties limit the full-sample count. These smaller panels have lower power and no new margins. No vote over outcomes or change to the full result. The lead, corrected and added margins were .064313, .056436 and .054740. The registered writer count leads by just one rating, and the paired mean difference is uncertain. Apply TP168 to the count as a separate stability check.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP176-count-halves.json](../../../docs/exchange/r42/block-44/results/TP176-count-halves.json) · [w39_week42_count_halves_registration.json](../../../scripts/w39_week42_count_halves_registration.json) · [w39_week42_writer_halves.py](../../../scripts/w39_week42_writer_halves.py) · [R42-TP176-readers.md](../../../docs/exchange/r48/R42-TP176-readers.md) · [TP176-count-halves-ratings.csv](../../../docs/exchange/r42/block-44/tables/TP176-count-halves-ratings.csv) · [Report builder](../../../scripts/r48_reports.py)
