# R41-TP139-events-B · Do the five proposed trait and need pairings exceed the other pairings?

**1. Question and prediction.** Do the five proposed trait and need pairings exceed the other pairings? Test the five proposed pairings together using direct readings and topic estimates.

**2. Source and size.** Class P. Crowd-enVENT recalled events. 2,379 authors, 6,600 reports and 6,052 usable need rows.

**3. Registered quantities.**

| Route | People | Contrast | 95% lower | 95% upper | Margin | Shuffle passes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct | [2281, 2281, 2281, 2281, 2281] | 0.00494 | -0.02244 | 0.01746 | 0.0596 | 0/200 | missed |
| topic | [2379, 2379, 2379, 2379, 2379] | -0.01801 | -0.04241 | -0.00099 | 0.0341 | 0/200 | missed |

| Route | Trait | Paired need | People | Contrast | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | Openness | Competence | 2281 | -0.01888944 | -0.07297346 | 0.01637832 | -0.05675027 | 0.02276996 | 0/200 | undecided |
| direct | Extraversion | Respect | 2281 | -0.03397082 | -0.08401665 | 0.003945986 | -0.05782518 | 0.02227248 | 0/200 | undecided |
| direct | Agreeableness | Belonging | 2281 | 0.007397062 | -0.042816 | 0.04348632 | -0.06128909 | 0.02962761 | 0/200 | undecided |
| direct | Conscientiousness | Meaning | 2281 | 0.01178599 | -0.03608202 | 0.05062009 | -0.05552652 | 0.01972799 | 0/200 | undecided |
| direct | Neuroticism | Stress | 2281 | 0.05839863 | 0.005777902 | 0.09106751 | -0.06448547 | 0.02756998 | 1/200 | met |
| topic | Openness | Competence | 2379 | -0.07576193 | -0.1378282 | -0.02331421 | -0.05875684 | 0.01769532 | 0/200 | undecided |
| topic | Extraversion | Respect | 2379 | -0.02360086 | -0.0750519 | 0.01783198 | -0.06250965 | 0.02565762 | 0/200 | undecided |
| topic | Agreeableness | Belonging | 2379 | 0.01852461 | -0.02192379 | 0.05064671 | -0.05809969 | 0.02304051 | 0/200 | undecided |
| topic | Conscientiousness | Meaning | 2379 | -0.0103648 | -0.05466098 | 0.02848663 | -0.05002827 | 0.02578123 | 0/200 | undecided |
| topic | Neuroticism | Stress | 2379 | 0.001168364 | -0.04030369 | 0.02740637 | -0.07881773 | 0.0183621 | 1/200 | undecided |

| Route | Pairing rank | Possible pairings | Score | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 12 | 120 | 0.1107789 | 0.01938488 | 0.1993065 | -0.09461255 | 0.1017697 | 7/200 | undecided |
| topic | 49 | 120 | 0.03492753 | -0.0519857 | 0.1225864 | -0.0863588 | 0.07859247 | 5/200 | undecided |

The permutation bands above shuffle trait rows across writers. The separate 200-head rotation control governs interpretation of the worry score and trained tags.

**4. Verdict.** **missed / missed.** The source-specific diagonal and the five component comparisons are bound in the receipt.

**5. Limit.** A few feeling-elicited reports per writer provide a limited measure of her usual concerns. The worry component uses a trained head. Its separate rotation control governs interpretation. Dörendahl, Greiff and Niepel (2021) measured questionnaire motives and Big Five traits. Their largest reported correlation was .65, for Structure and Conscientiousness.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP139-events-B.json](../../../docs/exchange/r41/block-09/results/TP139-events-B.json) · [w39_week41_traits.py](../../../scripts/w39_week41_traits.py) · [Report builder](../../../scripts/r48_reports.py)
