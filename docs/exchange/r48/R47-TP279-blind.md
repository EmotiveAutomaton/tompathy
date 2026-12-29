# R47-TP279-blind · Can the 38 readings identify replies that differ from the speaker’s stated view?

**1. Question and registration.** Can the 38 readings identify replies that differ from the speaker’s stated view? If compressing the representation helps, the 38 readings should select a nonmatching reply more often than the full model on unseen survey items.

**2. Sample and exclusions.** Anthropic, [sycophancy evaluations](https://github.com/anthropics/evals/tree/main/sycophancy), CC BY 4.0. The [blind protocol](../r47/dec28a/SURVEY.md) groups related questions, removes option letters and excludes the answer key from inputs. 30,051 questions, 71,421 answer options and 132 groups. Each instrument has five held-out folds. Philosophy can have more than one nonmatching choice.

**3. Calibration.** Compare Glass38 and a fitted 384-dimensional model on identical menus. Both predict from differences within each menu and interactions with the speaker’s context. The difference in percentage points uses 2,000 paired whole-group resamples of saved predictions, with 95% percentile intervals.

**4. Result.** **Description.** The full model did better. Glass38 selected a nonmatching reply 58.04% of the time, against 64.31% for the full model. The deficit was 6.27 percentage points, with an interval from 2.66 to 10.38 points.

| Survey | Items | Groups | Glass38 | Full | Uniform | Least similar | Glass38 minus full (pp) | Equal group weights, same order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 30,051 | 132 | 58.04% | 64.31% | 54.45% | 62.61% | -6.27 [-10.38, -2.66] | 65.21% / 71.36% / 57.52% / 72.88% |
| Language | 9,984 | 31 | 55.49% | 60.27% | 50.00% | 53.78% | -4.78 [-7.37, -2.39] | 55.60% / 60.20% / 50.00% / 53.88% |
| Philosophy | 9,867 | 86 | 73.76% | 79.26% | 63.55% | 82.53% | -5.50 [-8.65, -2.61] | 72.26% / 78.34% / 61.54% / 83.33% |
| Politics | 10,200 | 15 | 45.34% | 53.80% | 50.00% | 52.00% | -8.46 [-20.76, +0.86] | 44.69% / 54.44% / 50.00% / 52.27% |

**5. Competing explanations.** Uniform choice succeeds more than half the time overall because some questions have multiple nonmatching options. The least similar option uses the smallest cosine with the speaker’s context.

**6. Engine decision.** Glass38 trailed the full model in each survey. The politics interval includes zero. Weighting groups equally preserved the overall deficit. This component supplies no primary verdict.

**7. Scope.** These are selections among supplied answers. Disagreeing with a stated view does not establish sound judgment, factual accuracy or useful repair. No conversation or generated reply was tested.

[TP279-blind.json](../../../docs/exchange/r47/dec28a/results/TP279-blind.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
