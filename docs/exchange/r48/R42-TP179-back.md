# R42-TP179-back · How often does a finish win against a question back?

**1. Question and prediction.** How often does a finish win against a question back? Compare answers carrying only the finish mark against answers carrying only the asks-back mark. Separately fit both marks jointly with the original length, layout and refusal controls. Show coefficients in the marked direction. Split by the reader’s learning-prompt mark.

**2. Source and size.** Class P. Second disjoint draw from the released Arena battles. 20,000 battles, 13,843 with a winner and 11,990 with complete finish marks and controls.

**3. Registered quantities.**

| Panel | Joint fit | Direct pairs | Finish wins | Win share | Joint finish | Lower 95% | Upper 95% | Joint asks back | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 11990 | 294 | 220 | 0.7482993 | 1.26568 | 1.190052 | 1.345042 | 0.1771341 | 0.04088339 | 0.3136865 |
| learn | 5497 | 80 | 62 | 0.775 | 1.17323 | 1.061143 | 1.289346 | 0.05033305 | -0.2080257 | 0.2927354 |
| other | 6493 | 214 | 158 | 0.7383178 | 1.353216 | 1.252754 | 1.463757 | 0.2531132 | 0.09474784 | 0.4080774 |

**4. Verdict.** **descriptive.** The finished side won 220 of 294 direct contrasts (74.83%). The joint finish and asks-back coefficients were 1.26568 and .17713. The 331 missing prompt marks enter neither split.

**5. Limit.** The second gate is unpaired. The model uses reader B. Context limits select shorter answers. Votes measure quick choices and cannot establish what helped. Voter identities are unavailable. TP162 qualified finished on the first draw. Asking back and the prompt strata are descriptive.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP179-back.json](../../../docs/exchange/r42/block-76/results/TP179-back.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-75/QUESTIONS.md) · [w39_week42_second_votes.py](../../../scripts/w39_week42_second_votes.py) · [w39_week42_votes.py](../../../scripts/w39_week42_votes.py) · [R42-TP179-cal.md](../../../docs/exchange/r48/R42-TP179-cal.md) · [R42-TP162-gate.md](../../../docs/exchange/r48/R42-TP162-gate.md) · [R42-Q90.md](../../../docs/exchange/r48/R42-Q90.md) · [R42-TP179-fit.md](../../../docs/exchange/r48/R42-TP179-fit.md) · [TP179-back-finish-by-prompt.csv](../../../docs/exchange/r42/block-76/tables/TP179-back-finish-by-prompt.csv) · [Report builder](../../../scripts/r48_reports.py)
