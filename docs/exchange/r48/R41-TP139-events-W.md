# R41-TP139-events-W · Do the five proposed trait and need pairings exceed the other pairings?

**1. Question and prediction.** Do the five proposed trait and need pairings exceed the other pairings? Test the five proposed pairings together using direct readings and topic estimates.

**2. Source and size.** Class P. Crowd-enVENT recalled events. 2,379 authors, 6,600 reports and 6,147 usable need rows.

**3. Registered quantities.**

| Route | People | Contrast | 95% lower | 95% upper | Margin | Shuffle passes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct | [2296, 2296, 2296, 2296, 2296] | 0.00255 | -0.02484 | 0.01398 | 0.0596 | 0/200 | missed |
| topic | [2379, 2379, 2379, 2379, 2379] | -0.02076 | -0.04721 | -0.00247 | 0.0341 | 0/200 | missed |

| Route | Trait | Paired need | People | Contrast | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | Openness | Competence | 2296 | -0.02874978 | -0.07949327 | 0.005732423 | -0.05761245 | 0.03052093 | 1/200 | undecided |
| direct | Extraversion | Respect | 2296 | -0.01416776 | -0.06451587 | 0.02245873 | -0.06176337 | 0.02405638 | 0/200 | undecided |
| direct | Agreeableness | Belonging | 2296 | -0.01206283 | -0.06160622 | 0.02602303 | -0.05707718 | 0.0308967 | 0/200 | undecided |
| direct | Conscientiousness | Meaning | 2296 | 0.01142803 | -0.03941972 | 0.04426877 | -0.06632075 | 0.0232994 | 0/200 | undecided |
| direct | Neuroticism | Stress | 2296 | 0.05630178 | 0.005460824 | 0.0917961 | -0.06305381 | 0.02013287 | 0/200 | met |
| topic | Openness | Competence | 2379 | -0.07968252 | -0.1394216 | -0.02765232 | -0.05976679 | 0.01810154 | 0/200 | undecided |
| topic | Extraversion | Respect | 2379 | -0.02516772 | -0.08160816 | 0.01719138 | -0.06518871 | 0.02229018 | 0/200 | undecided |
| topic | Agreeableness | Belonging | 2379 | 0.01851873 | -0.02477675 | 0.05211854 | -0.05891539 | 0.02694394 | 0/200 | undecided |
| topic | Conscientiousness | Meaning | 2379 | -0.01977742 | -0.06782412 | 0.01985489 | -0.05266877 | 0.02312578 | 0/200 | undecided |
| topic | Neuroticism | Stress | 2379 | 0.002316202 | -0.04202389 | 0.03284842 | -0.07372141 | 0.02040513 | 1/200 | undecided |

| Route | Pairing rank | Possible pairings | Score | 95% lower | 95% upper | Permuted lower | Permuted upper | Shuffle passes | Operator verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 15 | 120 | 0.1000392 | 0.007420403 | 0.1876358 | -0.09921257 | 0.09341251 | 7/200 | undecided |
| topic | 65 | 120 | 0.01687777 | -0.07535897 | 0.1075523 | -0.08485245 | 0.08765961 | 3/200 | undecided |

The permutation bands above shuffle trait rows across writers. The separate 200-head rotation control governs interpretation of the worry score and trained tags.

**4. Verdict.** **missed / missed.** The source-specific diagonal and the five component comparisons are bound in the receipt.

**5. Limit.** A few feeling-elicited reports per writer provide a limited measure of her usual concerns. The worry component uses a trained head. Its separate rotation control governs interpretation. Dörendahl, Greiff and Niepel (2021) measured questionnaire motives and Big Five traits. Their largest reported correlation was .65, for Structure and Conscientiousness.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP139-events-W.json](../../../docs/exchange/r41/block-09/results/TP139-events-W.json) · [w39_week41_traits.py](../../../scripts/w39_week41_traits.py) · [Report builder](../../../scripts/r48_reports.py)
