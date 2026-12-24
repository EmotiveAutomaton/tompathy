# R45-TP255-v11-repair · Does adding the A+C mark improve held predictions over the four rival marks?

**1. Question and registration.** Does adding the A+C mark improve held predictions over the four rival marks? Repair and persuasion gains should both be positive.

**2. Sample and exclusions.** Cheng et al. (2026) Study 3 and Winning Arguments. Study 2 and AnnoMI withheld for incomplete support. 800 respondents nested in four scenario strata. Trust uses observed values only, with its small missing complement suppressed. CMV uses 6,369 replies from 1,418 threads.

**3. Calibration.** Both nulls had zero calls in each source. The middle dose recovered 187 to 200 of 200. Gaussian or Bernoulli held likelihoods use 2,000 paired whole-cluster draws inside strata. No second solver yet.

**4. Result.** **Could not say.** Both repair and award intervals include zero. Neither point estimate reached .005 nats. The fitted coefficient was negative on each endpoint.

| Panel | Target | Gain in nats | 95% low | 95% high | Mean coefficient |
| --- | --- | --- | --- | --- | --- |
| CMV | award | -0.000029 | -0.000156 | +0.000099 | -0.034011 |
| Cheng3 | repair_score | +0.000896 | -0.005119 | +0.006923 | -0.188458 |
| Cheng3 | response_quality | -0.001760 | -0.005601 | +0.001590 | -0.097233 |
| Cheng3 | return_likelihood | -0.000039 | -0.002900 | +0.002645 | -0.083008 |
| Cheng3 | trust_score | +0.001519 | -0.002711 | +0.005709 | -0.136253 |

**5. Competing explanations.** The five folds keep whole respondents or threads together. The baseline includes a log-length spline, politeness, format, praise, in-group language, lectures and hollow sympathy. The extra term is a frozen lexical conjunction.

**6. Engine decision.** The required joint comparison is unavailable. Keep the Holm slot at one and make no policy change.

**7. Scope.** A respondent score measures repair intention and a reply award measures persuasion. Neither observes reconciliation.

[TP255-v11-repair.json](../../../docs/exchange/r45/dec23a/results/TP255-v11-repair.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
