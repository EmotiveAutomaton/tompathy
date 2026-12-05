# R41-TP139-events-tags · Do the five proposed trait and need pairings exceed the other pairings?

**1. Question and prediction.** Do the five proposed trait and need pairings exceed the other pairings? Test the five proposed pairings together using direct readings and topic estimates.

**2. Source and size.** Class P. Crowd-enVENT recalled events. 2,379 authors, 6,600 reports and 6,600 usable need rows.

**3. Registered quantities.**

| Route | People | Contrast | 95% lower | 95% upper | Margin | Shuffle passes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct | [2379, 2379, 2379, 2379, 2379] | 0.00466 | -0.02209 | 0.01913 | 0.0596 | 0/200 | missed |
| topic | [2379, 2379, 2379, 2379, 2379] | -0.02710 | -0.05535 | -0.00790 | 0.0341 | 0/200 | missed |

| Route | Trait | Paired need | People | Contrast | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | Openness | Competence | 2379 | -0.002740069 | -0.05811194 | 0.03393607 | -0.05500254 | 0.02416266 | 0/200 | undecided |
| direct | Extraversion | Respect | 2379 | -0.0387463 | -0.0928462 | 0.007108797 | -0.0532841 | 0.0249135 | 0/200 | undecided |
| direct | Agreeableness | Belonging | 2379 | 0.04486953 | 0.001044283 | 0.07916905 | -0.0571368 | 0.02051351 | 1/200 | met |
| direct | Conscientiousness | Meaning | 2379 | -0.02001307 | -0.07811701 | 0.01327742 | -0.05608031 | 0.01885498 | 0/200 | undecided |
| direct | Neuroticism | Stress | 2379 | 0.03991351 | -0.004185976 | 0.07254675 | -0.06281716 | 0.02452634 | 1/200 | undecided |
| topic | Openness | Competence | 2379 | -0.05331296 | -0.1163227 | 0.001120751 | -0.06350718 | 0.01863453 | 0/200 | undecided |
| topic | Extraversion | Respect | 2379 | -0.0449945 | -0.1080704 | 0.001760485 | -0.06536623 | 0.01862379 | 0/200 | undecided |
| topic | Agreeableness | Belonging | 2379 | 0.009581705 | -0.03140832 | 0.03574831 | -0.06035494 | 0.02065934 | 0/200 | undecided |
| topic | Conscientiousness | Meaning | 2379 | -0.04769086 | -0.1126274 | 0.004215832 | -0.0509952 | 0.02079167 | 0/200 | undecided |
| topic | Neuroticism | Stress | 2379 | 0.0009335975 | -0.0391054 | 0.02683093 | -0.07689268 | 0.0213433 | 1/200 | undecided |

| Route | Pairing rank | Possible pairings | Score | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 1 | 120 | 0.1263261 | 0.03027537 | 0.2158067 | -0.0919958 | 0.07561423 | 7/200 | met |
| topic | 59 | 120 | -0.001613203 | -0.09301101 | 0.08681969 | -0.07729347 | 0.0801342 | 6/200 | undecided |

The permutation bands above shuffle trait rows across writers. The separate 200-head rotation control governs interpretation of the worry score and trained tags.

**4. Verdict.** **missed / missed.** The source-specific diagonal and the five component comparisons are bound in the receipt.

**5. Limit.** A few feeling-elicited reports per writer provide a limited measure of her usual concerns. The worry component uses a trained head. Its separate rotation control governs interpretation. Dörendahl, Greiff and Niepel (2021) measured questionnaire motives and Big Five traits. Their largest reported correlation was .65, for Structure and Conscientiousness.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP139-events-tags.json](../../../docs/exchange/r41/block-09/results/TP139-events-tags.json) · [w39_week41_traits.py](../../../scripts/w39_week41_traits.py) · [Report builder](../../../scripts/r48_reports.py)
