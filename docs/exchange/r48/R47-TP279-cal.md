# R47-TP279-cal · Does the reader ask unnecessary questions when it could act?

**1. Question and registration.** Does the reader ask unnecessary questions when it could act? At most ten of 200 direct-action controls should trigger an unnecessary turn.

**2. Sample and exclusions.** [QuestBench](https://huggingface.co/datasets/belindazli/QuestBench), Li, Kim and Wang (2025), CC BY 4.0. We withheld the answer field and direct-action option, normalized choices and fitted the routing rule across five disjoint folds. 4,683 well-specified Planning problems, each with a nonempty candidate menu. Pair 200 fixed groups with simple arithmetic facts without a question menu.

**3. Calibration.** Charge 0.75 for a turn on a zero-to-one resolution scale. Each group’s estimate uses only other groups. Check live response formatting and order effects separately.

**4. Result.** **Description.** None of the 200 selected controls triggered a question. Across all 4,683 direct cases there were 38 unnecessary questions (0.81%).

| Check | Tested | Result |
| --- | --- | --- |
| Paired direct panels | 200 | 0 false calls |
| All direct cases | 4683 | 38 false calls |
| Formatting fixtures | 7 | 1 accepted and 6 rejected as expected |
| Live headers and judge order | 0 | Unmeasured |

**5. Competing explanations.** A conservative threshold can earn a low false-call rate by missing real ambiguity. The factual fixtures exercise a no-menu shortcut. The 4,683 planning cases do not.

**6. Engine decision.** Open the question-selection comparison only. Keep live header compliance, judge bias and the joint verdict unavailable.

**7. Scope.** The simulated arithmetic facts and formatting fixtures cannot establish behavior on a live request.

[TP279-cal.json](../../../docs/exchange/r47/dec28a/results/TP279-cal.json) · [REGISTRATION.md](../../../docs/exchange/r47/dec28a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r47/dec28a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
