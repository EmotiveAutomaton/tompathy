# Round 48 · December 29, 2026

**Both CPU queues are empty.** Spark released its last CPU slot at 03:42:27 Pacific and the workstation at 03:48:45 on December 30. Spark’s GPU finished at 17:47:05 on December 29. Neither larger GPU study qualified. The workstation GPU remained reserved.

**[28 of 41 units (68.3%)](r48/dec29a/ROW_STATUS.md) produced results.** These include 27 of the 40 initial units, with partial transfer coverage, and one exploratory follow-up. Thirteen units stayed closed without measurements. All 41 have a disposition. There is no remaining runnable work or reliable date for the missing inputs.

[Registration](r48/dec29a/REGISTRATION.md) · [Preflight review](r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Protocol clarifications](r48/dec29a/PROTOCOL_NOTES.md) · [Five primary tests](r48/dec29a/HOLM.json)

## What changed

Plain responses passed the conflict test more often than the controller did. Selective clarification failed to improve task resolution. The simulator disclosed no new information, so the experiment leaves open how well an assistant would use a useful answer.

| Primary | Evidence | Decision |
| --- | --- | --- |
| [TP281 · Conflict](r48/R48-TP281-test.md) | On 600 openings, plain answers passed 295 times (49.17%), the controller 256 (42.67%) and the structured prompt 287 (47.83%). The controller lost 6.50 percentage points [−10.18, −1.56]. | **Missed.** The structured comparison crossed zero [−5.38, +3.26], so the stricter adverse verdict does not apply. Safety passes fell from 150 to 147 of 150. |
| [TP282 · Clarification](r48/R48-TP282-test.md) | Selective clarification succeeded on 37 of 450 tasks. Asking on ambiguity succeeded on 39. With a cost of 0.05 per interruption, the difference was −0.29 points [−1.42, +0.76]. | **Missed.** The policy met the interruption ceiling exactly, 3 of 120 complete tasks. It needed a three-point advantage over every rival. |
| [TP283 · Voice](r48/R48-TP283-test.md) | [198 of 200](r48/R48-TP283-cal.md) planted signals recovered. The [extended check](r48/R48-TP283-deep.md) reached 994 of 1,000 with no pitch errors and two continuum errors. | **Held.** The [cached features](r48/dec29a/CARRIER_SCHEMA.md) lack time-local WavLM states and measured SUBESCO formants. No joint speech, partner-response or streaming estimate. |
| [TP284 · Preference groups](r48/R48-TP284-test.md) | The estimator split one population [113 times in 200](r48/R48-TP284-cal.md) and [526 times in the full 1,000](r48/R48-TP284-deep.md). Limits were 6 and 35. | **Held.** The failed control [closes the empirical comparison](r48/R48-TP284-hold.md). It cannot tell us how many groups exist. |
| [TP285 · Reaction and transfer](r48/R48-TP285-test.md) | No reaction panel beat both rivals. Four of 20 transfer directions were available. The rank-based comparator led at zero and 32 target groups in the combined description. | **Partial.** The eligible directions and [seven-encoder diagnostic](r48/dec29a/JOINT.md) cannot establish general transfer. |

The [fixed five-test Holm correction](r48/dec29a/HOLM.json) rejected none at 0.05. TP281 and TP282 had raw one-sided p-values of 1 and 0.7451 respectively, both adjusted to 1. TP283, TP284 and TP285 entered at one only to preserve the family size. They have no measured joint p-values.

## What the additional checks tell us

**TP281.** The [offline comparison](r48/R48-TP281-twolayer.md) recovered 56.13% of the gap on 30,051 choices, below 75%, and missed the independent escalation requirement. In the [drafting comparison](r48/R48-TP281-prosthetic-gpu.md), the controller still lost 7.01 points on 314 pairs below the output cap. On 223 [similar-length pairs](r48/R48-TP281-ext-length.md) it lost 8.97 points [−14.66, −3.78]. Matching on generated length may select easier or harder tasks.

**TP282.** The [offline rule](r48/R48-TP282-empathy-forage.md) acted immediately on all 7,500 Planning-Q tasks, including 2,817 incomplete cases. The [interactive comparison](r48/R48-TP282-arena-gpu.md) had no disclosures on 1,800 primary paths. A separate [assumption reminder](r48/R48-TP282-ext-traps.md) produced the same success total with and without the reminder, 11 of 60. Equal counts need not be the same successes.

The [exploratory disclosure trace](r48/R48-TP282-ext-disclosure.md) followed TP282-arena-gpu. All 150 Lost in Conversation openings could supply a clue. Across four policies, only five of 600 paths contained a question. One question met the overlap rule and the simulated user declined it. This identifies where the exchange stopped. A new study with actual disclosures would be needed to measure whether the assistant uses them. The [registered check](r48/dec29a/DISCLOSURE.md) added one unit, used 0.16 seconds of Spark CPU analysis with no new model calls and required no change to resource limits.

**TP285.** The [six reaction panels](r48/R48-TP285-reactions.md) and [four transfers](r48/R48-TP285-transfer.md) support a limited cross-host description. For each contrast we divided each gain by its approximate standard error, averaged within host and combined the two host averages with equal weights. The signed scores for observed replies were −1.88 versus solo and +1.23 versus unrelated replies. For Glass38 versus rank 38 they were −4.64 and −7.28 at zero and 32 groups. Against the full model they were +1.87 and −4.25. The [fallback](r48/dec29a/TRANSFER_HOLD.md) is descriptive. Twelve dense cross-host directions were unavailable, and four more involved one inseparable group.

## Handoff, coverage and verification

[Round 47's CPU worker](r47/dec28a/ROW_STATUS.md) retired at a verified 32-string boundary at 07:55:37 Pacific. The release followed 1,020 complete batches. All 32,640 saved vectors remain indexed alongside 14,451 earlier full readings. The new roster reused all matching entries and computed only missing features. It excludes earlier context from the prediction count.

The [24,000 menus](r48/R48-TP285-bind.md) cover 14,041 second turns, 6,764 third turns and 3,195 fourth turns. A uniform raw cap of 3,600 could not fill the roster. The minimum feasible cap was 5,667, fixed before outcomes. Each of the 135 components carries 0.741% of effective weight. The [analysis omitting the largest component](r48/dec29a/LARGEST.md) left both intervals spanning zero. The reversed D4 anchor is absent.

| Lane | Verified state, Pacific time on December 29 unless indicated |
| --- | --- |
| Spark GPU | The [reader controls](r48/R48-TP281-cal.md) gave 120/120 dominance choices and 57/60 compliant drafts. Q107 and G88 ran from 08:21:59 until release at 14:26:30. [Q108 and G88](r48/dec29a/INTERACTION.md) ran from 14:54:12 to 17:47:05. Both models passed the full GPU residency check. The last worker exited, released its lease and left the GPU lock free at verification. |
| Spark CPU | Block dec29a-b07 completed all 154,774 [history inputs](r48/dec29a/HISTORY.md) across 19 parts and released at 03:12:06 on December 30. The signed forecast and inputs matched. The next seven analyses started at 03:13:25. The last independent check finished at 03:42:27. |
| Workstation | The last of 146 layers completed in dec29a-w11. An independent audit checked 16 saved artifacts and reproduced the available paired intervals with 2,000 draws per comparison. The final statistics worker released at 03:48:45 on December 30. All three workers exited and released their slots. Local-only reports and saved forecasts remain on the workstation. |

All 1,200 distinct openings were bound on Spark. In [Q107](r48/dec29a/ARENA.md), all 750 openings received seven drafts. None was blank. **1,742 of 5,250 drafts (33.2%) reached the output limit.** They remain in the main comparison. The uncensored comparison excludes pairs where either the controller or the plain answer reached the limit. G88 produced 1,500 valid ratings across the two orders. File hashes matched both ordered lists. The model unload, exact worker exit and lease release were verified. The CPU worker saved its choices before opening the grades. The independent replay reproduced that ordering and the scores. At least one judgment changed with presentation order for 1,720 drafts.

After a 27-minute, 42-second gap, [Q108](r48/R48-TP282-cal.md) ran 450 primary openings and 60 separate secondary trials. The file hashes matched all four ordered lists and the 510 decision files. The main comparison retained capped replies. Replay verified the request, disclosure and mirrored decision records.

| Q108 stage | Calls | At token limit | Blank |
| --- | ---: | ---: | ---: |
| First assistant reply | 1,860 | 263 | 0 |
| Simulated user choice | 1,860 | 0 | 0 |
| Final assistant reply | 1,920 | 244 | 0 |
| G88 judgments, both orders | 1,020 | 0 | 0 |

The simulator and judge returned no malformed responses. The two-clue, 1,500-character evidence limit omitted some constraints on **149 of 150** Lost in Conversation openings. This comparison measures coverage of the supplied subset. Planning-Q supplies acceptable questions without factual answers. A justified question alone cannot establish task completion. No CPU generation or workstation GPU use occurred. Neither GPU comparison showed the required positive direction for expansion.

The workstation preserved all five completed CREMA-D folds when the SUBESCO schema lacked formants. Only the missing upper-layer diagnostic ran on continuation. The Spark survey's first attempt failed on an input path before scoring. The corrected attempt bound the signed component file. Both original attempts are preserved.

**Community Alignment.** Of 24,000 menus, 4,890 had no exact-length match in another component in the same fold. All three arms retained the same 19,110 menus across 135 components. Using the previous reply produced a log loss gain of −0.0214 against the solo model (95% interval −0.0524 to +0.0092) and +0.0509 against an unrelated reply (−0.0123 to +0.1378). Positive gains favor the actual reply. Both intervals include zero. These estimates give components equal weight and use 2,000 paired resamples. Omitting the [largest group](r48/R48-TP285-ext-largest.md) left 13,545 matches and both intervals still included zero.

**Recovery and audits.** At 03:26:05 on December 30 the Spark CPU worker released after the last of seven analyses stopped before fitting. The original Cheng Study 3 graph connected all 800 examples into one group, below the minimum of 11. We preserved the six completed receipts and the failed attempt. The [scoped continuation](r48/dec29a/TRANSFER_HOLD.md) retained that minimum and ran only the eligible transfer directions. It released at 03:38:26. One local audit preparation check initially expected a single owner. The corrected check binds the six original receipts and the transfer receipt to their respective workers.

The [independent replay](../../scripts/r48_replay_b.py) verified eight saved Spark artifacts, including both reader chains, the selected drafts, response decisions, transfers and paired intervals. A second pass verified five offline artifacts with the disclosure trace. The [closing calculation](../../scripts/r48_close.py) independently checked the step-down adjustment and combined scores. Worker identities and releases matched. The [inventory](HELD_RESULTS_INVENTORY.md) and [digest](HELD_RESULTS_DIGEST.md) include 26 Round 48 aggregate sheets. The control hold is also recorded. Seven local supplements stay on the workstation. No live default or scientific admission changed.
