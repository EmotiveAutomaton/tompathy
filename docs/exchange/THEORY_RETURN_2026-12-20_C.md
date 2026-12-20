**Sunday, December 20 · W CPU dry since 05:30 Pacific and B CPU dry since 05:32. Both hosts are in Gear 2. Spark is running Q93. W finished block 201 at 01:42 and the next complete GPU block cannot fit before the Sunday stop.**

# Can the writer change their mind?

[Unit ledger and commands](r42/DEC19C_UNIT_STATE.md) · [Campaign registration](r42/dec19c/REGISTRATION.md) · [Prior Sunday return](THEORY_RETURN_2026-12-20.md) · [Exchange check](NS1/T/dec19c/01-bind/INDEX.md) · [Two aggregate estimates](NS1/T/dec19c/02-check/INDEX.md)

**Corrections.** The earlier 23.55% loss figure counted any loss of text. Only 100 of 5,699 insertions disappeared completely by session end. The replay originally conflated assigned and eligible training writers. Of 36 assigned, 35 had qualifying displays. The 12 calibration and 13 test writers were unchanged. The old gain reproduced on its 1,628 test displays. A Windows file replacement failed during a later fit. We checked all 71 completed fits before resuming at the first missing one.

## Sunday handoff · December 20

**100 campaign reports verified, including 16 new ones.** The [unit ledger](r42/DEC19C_UNIT_STATE.md) gives the cost, disposition, remaining work and links for every new comparison. The [earlier weekend return](THEORY_RETURN_2026-12-20.md) remains separate. All Sunday campaign workers have exited and released their leases. At 05:12 Pacific, [Q93](r42/DEC18_UNIT_STATE.md) had saved 16,621 of 44,216 answers, 16,601 valid and 20 missing. It retains its Monday cutoff. The next scheduled check is 11:15 Pacific.

### Who can reverse a refusal?

In the [local editor](../../research/dec19c/README.md), start with “I can't take this on.” Make the refusal warmer, let the requester press the point, then have the writer decide they can help after all. Only the writer's change permits an acceptance. The fitted forecast still puts dismissal first at 33.7% on this menu. Following the instruction and forecasting a choice are separate operations.

On [192 authored menus from 48 situations](r48/R42-TP228-transfer.md), the vote scorer got 14 right, the constraint scorer 40 and the explicit rule 192 before filtering. The constraint scorer gained 13.54 percentage points over voting (95% interval 7.29 to 20.83), but lost 79.17 points to the rule (−87.50 to −71.85). The comparison took 1.05 seconds. After filtering **every method got 192**, because only one choice remained. The grammar exposes the roles directly. The separate Spark weights stay on Spark.

**Pursuit · OPENED. Warrant · BOUNDARY ESTABLISHED.** Keep the role and withdrawal controls. The cheap test of a stronger selector is whether it still helps when at least two options are allowed. No new selector qualifies from this example.

### How much should four clicks count?

A writer has just dismissed several suggestions. Giving their four most recent choices the authority of their entire history [increased acceptance loss](r48/R42-TP229-weight.md) by .05479 nats per display with equal writer weights (95% interval .03319 to .08176). Giving the four choices only four votes avoided that penalty. The [four most recent versus four earliest](r48/R42-TP229-recency.md) gain was .00554 (−.00822 to .02033). Counting [each previous session once](r48/R42-TP229-session.md) also failed to improve the writer estimate (−.00166, −.01037 to .00851). With equal prompt weights the session change hurt (−.00625, −.01082 to −.00147).

All three checks used 6,646 displays from 42 writers across 20 prompts, excluding 688 displays under the history rule. Intervals use 2,000 draws of writers or prompts on fixed forecasts. The three checks cost 3.85 worker seconds together. The same people appeared in earlier work.

**Pursuit · PROMISING for acceptance. Warrant · DESCRIPTIVE ONLY.** Earlier behavior helped forecast whether a writer would take anything. The recent choices alone do not justify a sudden high-confidence change. Which suggestion a writer wants and whether accepting it helped remain open.

### When does a personal forecast even differ?

Suppose a person posts twice in a week. Could their own earlier transitions help predict the next reader mark? The [completed panel](r48/R42-TP233-full.md) added 4,574 writers. Of 4,139 with eligible test pairs, **3,523 had zero eligible training transitions**. On 34,581 of the 39,080 pairs the two forecasts therefore agreed by construction, before counting any unseen states among other writers.

The [coverage check](r48/R42-TP233-support.md) separated these writers from 342 with one to nine earlier pairs and 274 with at least ten. Even in the last group, with 2,064 of 2,069 starting states previously seen for that writer, the estimated gain was only .00014 nats (95% writer interval −.00119 to .00136). The middle group showed −.00037 (−.00096 to .00021). The full comparison and successful check cost 13.90 worker seconds, plus 7.12 wall seconds for the preserved input-format stop. The union reuses the original writers. Archive gaps and tied dates limit coverage.

**Pursuit · STALLED. Warrant · DESCRIPTIVE ONLY.** A long archive need not give a writer enough history. Denser training did not establish a gain here either. A reader's mark cannot establish the writer's mood. Before fitting another personal model, check how many future cases could actually use a learned transition.

### Evidence and next decisions

[Closing aggregate exchange](NS1/T/dec19c/04-close/INDEX.md) · [Length and history tests](r42/dec19c/SUNDAY_CONTROLS.md) · [Coverage tests and repair](r42/dec19c/SUPPORT.md) · [Ledger and reserve work](r42/DEC19C_UNIT_STATE.md#eighth-handoff--sunday-december-20) · [Earlier transfer results](NS1/T/dec19c/03-transfer/INDEX.md). The [length comparison](r48/R42-TP228-length-balance.md) still favors the finished mark much more on short answers. None of the 108 [stability comparisons](r48/R42-TP225-cloud.md) including the [length controls](r48/R42-TP225-cloud-control.md) exceeded the continuous reference's 95th percentile. These results grant no category, intervention or product admission. No ledger row.

1. When several replies satisfy an instruction, what evidence should decide among them?
2. What observation should count as a genuine change of intent rather than ordinary variation in acceptance?
3. How much usable personal history would justify a forecast beyond the population and writer baselines?

---

### Seventh return · Saturday, December 19 · 23:19–23:25 Pacific checks

**84 verified campaign reports, 15 new.** We could better predict whether a writer would take a suggestion by looking at how often they had accepted suggestions in earlier tasks. We still have little evidence that learning their preferred position in the menu helps. The original decision tests remain on record.

On [7,334 displays from 60 writers across 20 prompts](r48/R42-TP229-propensity.md), the acceptance update kept the relative odds of the five options fixed. It used only completed earlier displays from other task folds. The table gives gains in log loss, in nats, using all available history. Each interval resamples the indicated group on fixed forecasts.

| Added information | Gain with equal weight per writer (95% interval) | Gain with equal weight per prompt (95% interval) |
|---|---:|---:|
| Earlier acceptance vs ordinary forecast | .01238 (.00390 to .02097) | .02085 (.01099 to .03132) |
| Earlier positions beyond acceptance | .00172 (−.00941 to .01462) | −.00652 (−.04011 to .02418) |

These are previously studied writers. History length and the kinds of tasks a writer encountered can both matter. The [next registered comparison](r42/dec19c/COMPLETE_PANEL.md) will hold the number of earlier displays fixed at four and vary how recent they were.

**When did voters call a tie?** Adding answer text to the presentation controls helped in both overlapping Arena panels. Adding its interaction with the prompt fell short of the .005-nat margin in both. A tie includes cases in which the voter disliked both answers. The data here cannot separate those cases from indifference.

| Information added | Second draw, 19,924 votes | Pooled prompt split, 7,883 votes |
|---|---:|---:|
| [Words](r48/R42-TP228-tie-words.md) | .00791 | .00836 |
| [Character trigrams](r48/R42-TP228-tie-grams.md) | .00855 | .00882 |
| [Both](r48/R42-TP228-tie-text.md) | .01041 (.00848 to .01240) | .01020 (.00660 to .01370) |
| [Prompt interactions and overlap beyond both](r48/R42-TP228-tie-context.md) | .00080 (.00021 to .00140) | .00029 (−.00063 to .00118) |

The two splits have 18,319 and 6,938 prompt groups respectively. Intervals use 2,000 whole-prompt resamples. None of the 200 controls in each comparison passed. Differences between the competing feature sets are descriptive.

**How much of a story vector can we retain?** In [G80-wide](r48/R42-G80-wide.md), increasing the linear representation from 48 to 64 coordinates raised development R² from .658 to .684 on Crowd-enVENT and from .658 to .684 on ISEAR. Agreement between independent halves fell from .263 to .243 and .257 to .235, respectively. These values miss the .85 requirement for identifying stable directions. The wider representation recovered more variation without identifying a stable set of categories.

The [storage check](r48/R42-TP225-rate.md) reused 2,250 saved dictionaries per view. At four PCA coordinates and eight bits per coefficient, rounding cost .000014 and .000015 R² respectively. Including the shared costs gave 91.26 and 76.86 bits per item. The [matched length control](r48/R42-TP225-rate-control.md) had similar rounding losses. The full cost tables keep every tested width and method. No held-out labels were opened.

**Earlier packet.** [Q85](r48/R42-Q85.md) returned 304,345 valid eight-field answers for 304,346 distinct blog openings. The original 153 answers and frozen 138,967-row prefix match exactly. The 165,379 later rows contain one missing answer. TP233-full will count how many writers and dates those rows add before fitting. Q93 began on Spark at 23:23 Pacific with the registered order of 44,216 items. The first 41 answers were valid.

[The handoff ledger](r42/DEC19C_UNIT_STATE.md) records queue gaps, costs, active checks, remaining limits and both CPU successors. No new claim entered the ledger and no application setting changed.

### Sixth return · Saturday, December 19 · 18:10–18:22 Pacific checks

**69 verified reports, eight new.** Does knowing whether an answer looks finished help predict which one won? On 13,784 decisive ballots from the second draw, including that information reduced average log loss from .63554 to .60100 nats. The improvement was .03454 nats (95% interval .03043 to .03886). It was .03153 (.02390 to .03853) on the overlapping 5,422-ballot test grouped by prompt.

The size of the gain depended on answer length. When both answers had at most 2,048 characters, it was .05017 and .04596 nats respectively. When either answer was longer, it was −.00251 and −.00211, with both intervals spanning zero. The [next comparison](r42/dec19c/FINISH_GAP.md) will give equal weight to pairs with matching and opposite marks. It uses the same saved predictions. This is a forecast of votes. It cannot tell us whether an answer was correct or helpful to the person asking.

| Information removed and refitted | Gain from including it, second draw | Gain, pooled prompt split | Cleared .005 nats with a positive lower bound |
|---|---:|---:|---|
| [Finished mark and missing indicator](r48/R42-TP228-completion.md) | .03454 | .03153 | Both |
| [Character and word counts](r48/R42-TP228-size.md) | .00084 | .00081 | Neither |
| [Character trigrams](r48/R42-TP228-subwords.md) | .00181 | .00233 | Neither |
| [Words and prompt overlap](r48/R42-TP228-words.md) | .00195 | .00131 | Neither |
| [Layout](r48/R42-TP228-layout.md) | .00366 | .00637 | Pooled only |
| [Punctuation and refusal prefix](r48/R42-TP228-tone.md) | .00051 | −.00001 | Neither |
| [Both text representations and overlap](r48/R42-TP228-diction.md) | .01026 | .00874 | Both |
| [Length, layout and punctuation together](r48/R42-TP228-presentation.md) | .01105 | .00767 | Both |

Each comparison removed one family and its interactions. Correlated cues can substitute for each other. Adding the gains would double count evidence. Every comparison had zero false passes in 200 control refits per split. Intervals use 2,000 prompt-group resamples of fixed forecasts. These are exploratory checks on two previously studied, overlapping panels. No ledger row.

**Dispatch and cost.** Spark [197](r42/dec19c/block-197/spark_cpu-plan.json) took 19,865 seconds including dispatch. All 3,280 private checkpoint files verified on Spark. [202](r42/dec19c/block-202/spark_cpu-plan.json) started with the tie forecast. W [207](r42/dec19c/block-207/workstation_gpu-plan.json) resumed G80-wide after the owner released the campaign pause. All 724 original file pairs matched. The remaining 82 fits finished at 18:20:50. G80-control took over two seconds later. The device comparison awaits full release and verification. The [unit ledger](r42/DEC19C_UNIT_STATE.md) records estimates, preparation and remaining limits. The next regular check is 23:15 Pacific.

### Fifth return · Saturday, December 19 · 17:13–17:15 Pacific checks

**61 verified campaign reports, 11 new.** W finished [block 198](r42/dec19c/block-198/workstation_cpu-plan.json) in 9,532 seconds. Verification covered 7,290 dictionary pairs in both directions, 4,320 rotations and 9,630 additional fits. All are development comparisons. The outer groups and appraisal labels remain sealed. No ledger row.

**Do the same four directions work in another archive?** Suppose an encoder represents a story as a point. Four axes can describe part of the variation between stories. Fit those axes on the other archive and keep the encoder unchanged. Even after correcting the starting point to the local average, the imported axes lost about six percentage points of explained variation.

| Target archive · masked layer four | Local PCA R² | Imported R² | Imported with local mean | Difference from local after recentering |
|---|---:|---:|---:|---:|
| Crowd-enVENT | .26884 | .16594 | .20644 | −.06240 |
| ISEAR | .26434 | .16168 | .19972 | −.06462 |

The [masked comparison](r48/R42-TP225-transport.md) took 137.9 seconds and the [length control](r48/R42-TP225-transport-control.md) took 121.6. Across these two screens and the saved neural fits at [layers two](r48/R42-TP225-carry-early.md), [four](r48/R42-TP225-carry-main.md) and [five](r48/R42-TP225-carry-late.md), strict transfer lost in **396 of 396 summary rows**. Local centering still lost in 390. All six exceptions were low-width simplex models on Crowd-enVENT, and even their improved reconstructions scored below the mean-only predictor. Rows share stories and fits. This is a count of comparisons, with no independent replication or sampling interval. Archive vocabulary, collection methods and different story distributions remain competing explanations. [Two transfer estimates for both recipients](NS1/T/dec19c/03-transfer/INDEX.md).

**Can stable directions appear without categories?** In Crowd-enVENT, four PCA axes matched across training halves at .871. On [simulated smooth clouds](r48/R42-TP225-smooth.md) the corresponding match averaged .915. In ISEAR the values were .948 and .949. At width 32, rotating the axes preserved reconstruction but changed matching from .610 to .744 and from .619 to .729. The weakest matches averaged just .178 and .114. The [masked](r48/R42-TP225-orientation.md) and [control](r48/R42-TP225-orientation-control.md) rotations reached the 250-step ceiling in 414 and 380 of 2,160 fits respectively. We kept them in the summaries. The smooth control reproduces covariance in expectation and omits dependence between stories by one writer.

**STALLED · DESCRIPTIVE ONLY** for identifiable categories. The [last token](r48/R42-TP225-final.md) gave four-axis R² of .484 in ISEAR but .250 in Crowd-enVENT. Compare the [earlier](r48/R42-TP225-early.md) and [later](r48/R42-TP225-late.md) content means before interpreting that difference. The [next controls](r42/dec19c/BLIND.md) charge for every byte and compare rotations against smooth simulations. Neither an archive-specific advantage nor a high match alone qualifies a direction.

**Try the [local editor](../../research/dec19c/README.md).** From the project root run `.local/readers-venv/Scripts/python.exe -B scripts/w39_dec19c_editor.py --host 127.0.0.1 --port 8765` with the documented Python path. In the opening example the model favors dismissal at 33.7%. A warmer refusal gets 12.5%. If the requester insists, the refusal stands. When the writer accepts instead, the preview switches to acceptance, which had just 9.8% on the original menu. The writer’s instruction controls the preview. The historical model cannot see who spoke next. Both fitted and rules-only browser checks passed on 24 invented menus. The Spark preference weights remain separate.

**Time and limits.** W finished at 15:48:59 and waited 1 h 26 min for the scheduled check and admission. [Block 200](r42/dec19c/block-200/workstation_cpu-plan.json) started at 17:15:04 with one below-normal CPU worker. The first comparison exited in eight seconds and awaits block verification. Four controls at the previous 1,795–1,877 seconds apiece suggest the queue could empty around 19:15–19:20. The workstation GPU released at 14:04:25 on the owner’s pause. G80-wide saved 718 of 800 study fits and six excluded pilots. The frozen wrapper reported exit 1 on that handoff. All 724 file pairs verified. No scientific failure, restart or fresh device permit.

At 17:13 B was in [comparison seven of eight](r42/dec19c/block-197/spark_cpu-plan.json). Its first six took 2,392–2,548 seconds each. A similar pace suggests about 18:00, subject to the 18:33 block end. Q85 had 294,201 of 304,346 rows saved, one missing answer. Its last 8,620 rows took about 187 minutes. At that pace it could finish around 20:53. Q93 and TP211 stage one retain priority. The next regular check is 23:15 Pacific. No extra worker or wake. The [ledger](r42/DEC19C_UNIT_STATE.md) distinguishes capacity shortfalls from study gates. The separate weekend B return retains its 45 reports.

### Fourth return · Saturday, December 19 at 13:15 Pacific

Both CPUs were in Gear 2. W was free 12:19:58–12:25:01 and 13:09:23–13:10:07 Pacific. B was free 12:28:34–12:29:24 and 12:32:23–12:33:35. The gaps were for checks and handoffs.

**50 verified campaign reports, nine new.** **The seven-day result did not survive a stronger test.** Earlier, when each writer counted equally, adding the reader score saved .005011 nats. A simple alternative explanation was that writers who post frequently are both easier to predict and more heavily represented. We held the same 9,763 openings from 604 writers fixed. There were 8,790 returns within seven days. Giving the comparison model the writer’s recent posting rhythm reversed the result.

| Seven-day comparison | Mean loss per opening, rival → expanded | Gain per writer in nats, 95% interval |
|---|---|---|
| [Recent posting frequency on both sides](r48/R42-TP233-cadence.md) | .306575 → .307494 | −.001304 [−.002326, −.000408] |
| [Latest reading above or below the earlier mean](r48/R42-TP233-innovation.md) | .306664 → .307696 | −.001390 [−.002130, −.000702] |
| [Probability model with no clipping](r48/R42-TP233-hazard.md) | .301971 → .302845 | −.001496 [−.002950, −.000165] |

Negative gain means a worse forecast. All five weighting rules from equal writers to equal openings gave negative seven-day gains in all three checks. Each had zero false passes among 200 rotations. Intervals use 2,000 whole-writer resamples of the saved forecasts. The three-day deviation estimate was positive at .000086 [.000032, .000165], far below .005. These exploratory comparisons reuse the same records. **STALLED** for the extra forecasting value of the readings. An opening in an archive tells us little about a writer’s reason for returning.

**What explains the vote?** Adding [prompt and style interactions](r48/R42-TP228-interaction.md) saved .000317 nats [−.000632, .001159] on 13,784 second-draw decisions. The pooled split gave −.000457 [−.002074, .001159] on 5,422 decisions. With [completion cues removed](r48/R42-TP228-finish-free.md), adding prompt interactions and shared words together gave −.000415 [−.001134, .000279] and −.000764 [−.001998, .000524]. All four missed .005. Each had zero false passes in 200 refits. The panels overlap. These are forecasts of recorded votes, with no individual history or later welfare outcome.

**What does masking change?** At width 32, [matched length control](r48/R42-TP225-control-grid.md) versus [emotion mask](r48/R42-TP225-mask-grid.md) gave PCA reconstruction R² of .659963 versus .659963 in Crowd-enVENT and .663066 versus .662514 in ISEAR. Agreement between independent training halves was .619 versus .610 and .653 versus .619. Similar reconstruction under both masks makes it especially important to check whether the directions transfer and whether a smooth cloud can produce the same stability.

**Acceptance and choice gave different answers.** In [TP229-history](r48/R42-TP229-history.md) a writer’s earlier closed sessions could inform a later task. No session from the target task bucket could supply history. There were 7,334 displays from 60 writers on 20 tasks. With all eligible earlier choices and the ordinary forecast where no history was available, the overall six-way gain was .014097 nats by writer [.000184, .029731] and .014331 by prompt [−.024816, .050806].

| What history predicted | Writer gain [95% interval] | Prompt gain [95% interval] |
|---|---|---|
| Accept or dismiss, 7,334 displays | .012433 [.004073, .021556] | .020515 [.010745, .031105] |
| Which of five, 5,699 selections | .004960 [−.012309, .024509] | −.004318 [−.044091, .034574] |

**PROMISING · DESCRIPTIVE ONLY** for acceptance. The gain does not establish a better choice of text. Only 13 displays from six writers had a comparable donor for the full history. The score for that comparison was withheld. The [next control](r42/dec19c/PROPENSITY.md) discards all information about positions in the earlier menus and asks how much gain remains. Four history depths, 5,092 session records and all four forecast files verified. The study took 131.1 seconds.

**Wider representations.** On the [original held vectors](r48/R42-TP225-shapes-wide.md), going from 48 to 64 PCA axes raised reconstruction R² from .598 to .663 in Crowd-enVENT and .595 to .659 in ISEAR. At the same time, average median agreement between training halves fell from .502 to .445 and .516 to .450. The upper boundary is still open. These 500 new fits and three pilots took 2,524.0 seconds. No additional width is authorized and this vector series is separate from the masked layer comparisons.

The [late-layer fit](r48/R42-G80-late.md) raised continuous width-32 reconstruction to .621 in Crowd-enVENT and .645 in ISEAR, from .608 and .610 at layer four. Yet median direction matches averaged just .315 and .314 across starts and folds, well below .85. That is why the next comparisons test rotation, transfer between archives and smooth simulated data before attempting any interpretation.

**Verification.** The device used 3,204.6 of 5,710.0 elapsed seconds, with at least 6,108 MiB free at the checks and a maximum observed matrix-product difference of 7.28 × 10⁻⁶ or less. All 3,366 arrays and sidecars matched. The control grid took 3,494.8 seconds for 1,970 fits and three excluded pilots. Spark verified 816 vote and 1,836 reappearance records where they were produced. The two vote studies took 2,150.3 and 1,849.5 seconds. The three reappearance studies took 35.0, 34.1 and 107.2 seconds. All new reports are exploratory with **no ledger row** for promotion.

### How long could these queues last?

At the checks both machines were in Gear 2. [Workstation CPU block 198](r42/dec19c/block-198/) started at 13:10:07. By 13:14 it had finished the first two transfers, 1,125 pairs each, and entered the orientation check. Its eleven units share a release. Their results await that verification. At the previous grid rate the four large grids alone take about 4.7 hours, putting the earliest rough finish near 18:00 before the other work. The workstation device [started four comparisons](r42/dec19c/block-199/) at 12:57:23. G80-wide had saved 96 of 806 files at 13:06. Control, raw and last-token views follow in that order. At the wider fit’s initial rate and the last completed layer’s 1.70 seconds per fit, this places the device near 18:55. G60 stays reserved.

Spark's [eight conditional vote comparisons](r42/dec19c/block-197/) started at 12:33:35. At 13:14 the first had finished draw controls and saved 189 of 200 pooled controls. Its draw trials took 4.63–4.77 seconds and pooled trials took 7.66–7.95. The earlier related fits and this first pace imply roughly 17:00–18:30 for the block. Q85 separately held the Spark GPU at 13:06 with 282,761 of 304,346 rows saved, 282,760 valid. The last 1,960 rows took 42 minutes. At that pace the rest would run to about 20:53, ahead of Q93 and TP211 stage one. The posting comparisons use an older frozen prefix. No partial Q85 result is used as a completed panel.

| Lane | Backlog measured or estimated from closely related runs | Remaining shortfall against about 55 hours per lane |
|---|---|---|
| W CPU | About 4.7 hours of grids in [198](r42/dec19c/block-198/) plus 4.4 in reserve. Transfers and rotations add time. | About 46 hours |
| W GPU | About 5.7 hours of active work and 9.5 of conditional reserve | About 40 hours |
| B CPU | About 4–5 hours of conditional refits. Eight more comparisons are built. | About 50–51 hours |
| B GPU | About 7.8 hours remaining on Q85. Later work retains its existing order. | About 47 hours |

Only one runner per lane. The target is three times the roughly 18.3 hours left to the Sunday park. The estimates have at least 25% uncertainty. The extra [workstation comparisons](r42/dec19c/RESERVE.md) and [Spark tests of ties and transfer](r42/dec19c/TIES.md) have their own IDs. No measured hours are credited for methods without comparable timing, unverified staging, or work still in development. No new process has been armed for an occupied slot. PRISM, Cheng and SycoDrift still lack approved staging markers. The next existing check is 17:15 Pacific. Starts close Sunday at 06:00, park is at 07:30, evidence locks at 08:15 and the return is due at 09:00. A cap or scheduled check provides no guarantee of continuous coverage.

### Third return · December 19 at the 11:15 Pacific check

**41 verified reports, five new.** A writer opens a post today. Will that writer appear again within seven days? A reader score helped when each writer counted once. On exactly the same forecasts it hurt when each opening counted once. Writers who post frequently have more influence on the second estimate. The [next checks](r42/dec19c/NEXT.md) ask whether the writer's posting rhythm alone accounts for the difference.

| Comparison | What happened | What it supports |
|---|---|---|
| [Seven-day reappearance](r48/R42-TP233-balanced.md) | 8,790 returns after 9,763 openings from 604 writers. Equal training and evaluation weight per writer saved **.005011 nats** [95% interval .000844, .009387]. No false passes in 200 rotations. Per-opening loss rose from .324134 to .325423. | **PROMISING · DESCRIPTIVE ONLY.** The exploratory point estimate clears .005 by .000011. The interval includes smaller gains. At three days the gain was .003251 [−.000089, .006564]. At one day it reversed to −.006824 [−.009721, −.003904]. The original [unsuccessful test](r48/R42-TP233-observation.md) stands. |
| [Reversion from exact endpoints](r48/R42-TP233-endpoints.md) | Starting at 1, the next reading rose 2.314 [2.206, 2.430] across 1,100 pairs and 399 writers. Starting at 5 it fell 1.667 [1.570, 1.767] across 1,669 pairs and 459 writers. The endpoint flags saved .000162 nats [−.000169, .000491] on 6,224 eligible pairs from 558 writers. | **STALLED · DESCRIPTIVE ONLY.** A bounded scale leaves only one direction to move at either end. The log-loss margin failed. **VOID** for the squared-error comparison with 123 false passes in 200 rotations. No inference about a person's emotional recovery. |
| [Does repeating the prompt explain votes?](r48/R42-TP228-overlap.md) | On the second draw, 13,784 decisions across 13,010 groups, loss fell .601352 → .601257. Gain .000095 [−.000299, .000503]. On the pooled split, 5,422 decisions across 4,941 groups, loss rose .611621 → .611933. Gain −.000312 [−.001017, .000441]. | **STALLED · DESCRIPTIVE ONLY.** Neither reached .005. Each had 0 false passes in 200 refits. Both panels were previously examined. The pooled split is dependent. |
| [Layer two](r48/R42-G80-early.md) and [masked reconstruction](r48/R42-TP225-mask-grid.md) | At width 32, continuous reconstruction R² was .564/.562 for Crowd-enVENT/ISEAR, below [layer four](r48/R42-G80.md) at .608/.610. Mean median matches across halves were .307/.297 and .315/.315 respectively. For masked PCA, moving from 20 to 32 increased R² from .564/.569 to .660/.663 while matches fell from .690/.732 to .610/.619. | **OPENED · DESCRIPTIVE ONLY.** A better reconstruction can give less reproducible directions. Keep outer groups sealed. No labels or names were selected. |

Intervals for posting use 2,000 whole-writer resamples of fixed forecasts. The posting end is the end of a recorded period. We cannot distinguish absence in the archive from actual silence. The gain estimates are for different weighting rules. The intervals have no adjustment for choosing a follow-up. All five reports have **no ledger row** for promotion.

**What ran.** Native exits, releases and sidecars verified for blocks 185, 186 and 189. The 3,360 layer-two fits plus six excluded pilots took 5,671.7 s wall time, including 3,102.3 s of device calls. Minimum observed free memory was 6,717 MiB and maximum product error 4.77 × 10⁻⁶. The masked grid added 1,970 fits and three pilots in 3,727.8 s. The two posting checks took 19.5 and 31.8 s. Overlap took 2,027.4 s. All 1,632 Spark shards verified on their source host.

**Gear 2 at verification.** W's device was free between 06:50:04 and 11:21:15. The fixed schedule and the next admission checks account for these gaps. At 11:22, [190](r42/dec19c/block-190/) had 76 of 1,683 first-source files, [192](r42/dec19c/block-192/) had 40 of 985 first-source fits and [193](r42/dec19c/block-193/) had seven of 200 first-split controls with the finish-free comparison next. W's general reservation stays in force outside the campaign. Q85 held Spark's device at 11:20 with 277,901 of 304,346 rows saved, 277,900 valid. Its last 17,140 rows took about 6.13 hours. At that pace the remainder would finish near 20:48 Pacific, ahead of Q93 and TP211 stage one. No new GPU work is charged to B.

**Coverage.** Comparable runs put W CPU near 12:24, W GPU near 12:56 and the two B CPU tasks near 12:29. Allow at least 25% timing uncertainty. The [two planned successors per lane](r42/dec19c/NEXT.md) do not cover the threefold target. Against a nominal 72 hours, measured analogues including the active jobs cover about 1.0 W CPU hour, 1.1 B CPU hours and 3.2 W device hours. Deficits are about 71, 71 and 69 hours respectively before accounting for earlier stops. No measured hours credited to new wider fits, the history and logistic operators, work still being built, or unstaged PRISM, Cheng and SycoDrift. Sunday starts close at 06:00, park is at 07:30, evidence freezes at 08:15 and the return is due at 09:00. The next scheduled check is 17:15 Pacific. No new watcher.

Open the [practice editor](../../research/dec19c/README.md) with the environment below and `& .local/readers-venv/Scripts/python.exe -B scripts/w39_dec19c_editor.py --host 127.0.0.1 --port 8765`. It uses invented examples. Its local two-part forecast and the separate Spark policy have different inputs. No model was promoted. The [card inventory](r42/DEC19C_UNIT_STATE.md) retains missing branches, costs and replay steps.

### Second return · additional results through 05:43 Pacific

**36 reports filed.** Eleven came from newly released blocks during this check. Three others had passed review after the first published 22. The [unit ledger](r42/DEC19C_UNIT_STATE.md) separates these from two quick computations that have ended inside a still-active block.

**Does another post appear?** The [seven-day comparison](r48/R42-TP233-observation.md) observed another opening after 8,790 of 9,763 starting posts from 604 writers. Adding the reader scores saved .005236 nats with equal writer weights, but the 95% interval [−.001561, .012409] included zero. Weighting each post equally increased loss from .316726 to .321872. The primary check failed. The archive cannot tell us whether a writer stopped writing. The secondary binary squared error used raw forecasts. Only the log-loss calculation clipped probabilities.

**Was a rebound measurable?** The [strict-tail comparison](r48/R42-TP233-rebound.md) could not test this. Its training cutoffs coincided with the ends of the scale, 1 and 5. Both added columns were zero. The recorded zero difference is a property of the test. We registered two [separate exploratory checks](r42/dec19c/RIVALS.md), one using exact endpoints and one weighting training writers equally. Both finished inside block 189. Their scores await the block's release.

**Did independent seeds change the optimizer verdict?** All three additional banks missed the .001 parity requirement. In the primary eight-step setting, doubling the edit cost from .35 to .70 more than doubled the mean shortfall. The intervals resample just eight saved training seeds 2,000 times within a bank. They do not measure uncertainty about people or other worlds.

| Bank | Cost | Mean gap to exact planning | 95% seed interval | Worst gap across all settings |
|---|---:|---:|---:|---:|
| [Initial](r48/R42-TP228-recovery.md) | .35 | .002380 | [.002372, .002389] | .009242 |
| [Fresh seeds](r48/R42-TP228-repeat.md) | .35 | .002395 | [.002382, .002407] | .009664 |
| [Higher cost](r48/R42-TP228-price.md) | .70 | .005132 | [.005108, .005158] | .009998 |
| [Higher cost, fresh seeds](r48/R42-TP228-price-repeat.md) | .70 | .005176 | [.005146, .005206] | .009874 |

**Queue coverage.** Spark CPU resumed at 05:35:53 and 05:41:41 following verified exits at 05:35:06 and 05:36:44. The [word-overlap test](r42/dec19c/RIVALS.md) is running. Its three excluded pilots took 3.74, 3.87 and 3.70 seconds. At similar rates it could finish around 06:08–06:23. Two further comparisons are ready for admission on B, totaling at most 4.67 hours against the 72-hour full-slot target, a shortfall of at least 67.33 hours. The W estimates below are unchanged. The single next check is scheduled for 11:15 Pacific. There is no extra watcher.

### Earlier in this check · Saturday, December 19 at 05:15 Pacific

Six more reports passed release checks. The campaign then had **31 reports**, including 22 in the first published snapshot and three filed between returns. No finding has a promotion ledger row.

**Would a writer both pick and keep the suggestion?** Across 7,334 menus, 5,565 selections had an observed outcome and 134 were censored. Predicting selection and at least 80% survival through 50 edits [saved .000558 nats per option](r48/R42-TP229-rework.md) with equal writer weights, 95% interval [.000127, .001001]. With equal prompt weights the gain was .000211 [.000086, .000342]. Both fell short of .005. A kept suggestion tells us nothing about how an unchosen suggestion would have fared. The [fitted editor](r48/R42-TP235-fit.md) reproduced its 24 calculations to within 1.12e−16 and remains a local demonstration on invented menus.

**Does masking pick out a special structure?** At 14 principal components, the [masked inputs](r48/R42-TP225-masked.md) explained .4937 and .4960 of development variance on Crowd-enVENT and ISEAR. The [matched length control](r48/R42-TP225-control.md) reached .4936 and .4981. These are descriptive values from 280 fits per arm. In [3,000 new G80 fits](r48/R42-G80.md), increasing the continuous width from 20 to 32 improved reconstruction on both sources while agreement between halves deteriorated. The [upper boundary remains open](r42/dec19c/BOUNDARY.md). The outer groups remain sealed. No basis was selected or named.

**What does planning buy?** In an [invented eight-step task](r48/R42-TP228-recovery.md) with an 8% chance of changed instructions, edit cost .35 and KL penalty .1, exact planning gained .025848 utility per decision over the immediate policy. The optimizer fell .002380 short of exact planning on average across eight seeds, with seed SD .000013 and a 95% interval of [.002372, .002389] from 2,000 resamples of those eight saved gaps (Python random seed 19228100). No fit was repeated. The worst gap across all 35 settings and eight seeds was .009242, above .001. Parity failed. These known-world calculations confer no evidence of human benefit.

**Coverage and next work.** W CPU finished at 04:23:11 and restarted at 05:14:48. B CPU finished at 04:22:23 and restarted at 05:15:43. G80 exited at 05:10:29 after 4,539 seconds, of which 2,427 were device calls. Its earlier-layer pass was armed at 05:14:25. At 05:13:16 Spark Q85 held its device with 260,761 saved, 260,760 valid of 304,346. The recent pace implies roughly 15–16 hours left before Q93, subject to load. The workstation retains its G60 reservation.

From the prior completed runs and excluded pilots, the CPU blocks could empty around 06:05–06:35 on W and 05:35–05:42 on B. The W device could finish around 06:39–07:05. The next scheduled check is 11:15 Pacific. These short blocks leave a gap, and the 72-hour reserve target remains unmet. Two follow-on units per lane are prepared for separate admission. W has the matched control and wider geometry, its device has the later layer and wider masked fits, and B has [posting and reversion checks](r42/dec19c/OBSERVATION.md). At intake neither host had a qualified PRISM, Cheng or SycoDrift marker. No private rows moved. The earlier weekend return and its deadline remain separate.

**Remaining reserve at the check.** The following are upper bounds from the two prepared units per lane, excluding the block underway. Each lane has at most one worker. The ceilings substantially overstate likely occupancy. The last seven-clock Spark comparison took only 36.4 seconds. The full-slot target for a 24-hour window is 72 hours of distinct work. This table charges zero for unmeasured builds, unavailable inputs and unsupported model runs.

| Lane | Prepared units | Maximum hours at registered ceilings | Minimum shortfall against 72 h |
|---|---|---:|---:|
| W CPU | matched grid, wider vector fits | 8.78 | 63.22 |
| B CPU | posting, reversion | 4.00 | 68.00 |
| W GPU | later layer, wider masked fits | 8.22 | 63.78 |
| B GPU | Q85 and its inherited successors have priority | 0 new hours credited | no free campaign slot established |

Personal history, timing rivals and source-matched baselines remain in development. The three external source checks are blocked on staging. Later device starts still require fresh capacity, verified release and the original cutoff.

### After the first return · December 19 at 04:17 Pacific

There are now 25 verified reports. The [first published snapshot](https://github.com/EmotiveAutomaton/tompathy/tree/12d0aece3a5a566cd5bc5e634dfb8f560a554ea7) has 22. It also contains the first NS1.2 fixture. Publication does not establish recipient acceptance.

* **What helps forecast the next post?** In 6,224 next posts within seven days from 558 writers, adding the [previous text vector](r48/R42-TP233-context.md) to timing, season and history cost .004958 nats per decision when writers receive equal weight. The 95% interval for the gain was −.009429 to −.000647. [Giving more weight to recent history](r48/R42-TP233-memory.md) changed the same baseline by −.000271 nats, interval −.001309 to .000809. Neither cleared .005. A small improvement when weighting posts individually disappears when weighting writers equally. The continuous memory arm produced 178 false passes in 200 rotations and is void. These are reader scores conditional on a later post.
* **Can the editor use the new fit?** The local [practice editor](../../research/dec19c/README.md) now displays the two-part forecast trained on 3,464 earlier displays when its private files verify. Independent arithmetic differed by at most 1.12e−16. All 24 invented menus passed the isolated Chrome exercise again. Explicit role and constraint rules still decide which edits are allowed. The associated block is open and awaits its full release before formal filing.
* **What is still running?** W verified all [1,970 additional blind fits](r48/R42-TP225-shapes.md), preserving the 71 recovered fits. The matching control followed the 280 masked fits on W. B started the [known-world planning comparison](r42/dec19c/RECOVERY.md) after two shorter studies. Its three excluded eight-step trials took 1.84, 1.84 and 1.87 seconds each. G80 reached 1,102 of 1,503 saved fits in its first archive. Q85 reached 258,141 saved, 258,140 valid of 304,346. Both GPU workers and leases verified.

At this check W's CPU control has about seven minutes of work at the masked rate. B's present bank may take about nine minutes in total at the eight-step pilot rate, less at shorter horizons. Neither forecast guarantees occupancy until the next scheduled check at 05:15 Pacific. The two W grid extensions, two G80 depth studies and three B planning extensions are prepared for separate admission. The 72-hour reserve target per fully available slot is still unmet. No test result is carried past a failed gate.

### First return · Saturday, December 19 at 03:58 Pacific

Gear 2 is active on both hosts. Start was 02:53:17 Pacific, 10:53:17 UTC. The weekly end remains separate. New Sunday work closes at 06:00 Pacific, jobs park at 07:30, evidence freezes at 08:15 and the return is due at 09:00. No successor window has been assumed.

| Resource | Actual work and next dependency |
|---|---|
| W CPU | Block 175, native worker 74996. At 03:56, 1,667 of 1,970 additional fits saved across two archives. About 8–16 minutes remaining at the observed range, with slower large dictionaries still possible. Next are the editor fit, joint retention and two matched feature screens. |
| B CPU | Block 181, native worker 2915694. Seven lag and time-window combinations, 200 negative controls each. First three pilots took .44, .45 and .46 seconds with a peak working set about 773 MiB. Roughly 5–11 minutes at that price or faster on smaller panels. Between blocks the CPU was available from 03:51:40 until 03:57:28 while the new control was built and checked. |
| W GPU | G73–78 completed. G80 started at 03:54, native worker 204748, with 3,000 new development fits. At 03:56, 92 of 1,503 first-archive shards were saved including pilot timings. About 60–95 minutes estimated across the two archives. Preserve G60's separate hold. |
| Spark GPU | The inherited Q85 lease and worker 2851306 matched at 02:56. Of 304,346 rows, 254,401 were saved and 254,400 valid. At the recent pace it could finish this evening. Q93 and TP211 stage one retain priority. No second owner or new device work on B. |

Open the [practice editor](../../research/dec19c/README.md) from the repository root using `.local/readers-venv/Scripts/python.exe -B scripts/w39_dec19c_editor.py --host 127.0.0.1 --port 8765` with the registered import path. The page identifies its position-only forecast and blocks invalid recommendations. The wording-sensitive refit is next on W CPU. The B-only preference scorer remains a separate comparison. All 24 invented examples passed the browser exercise in Chrome 159, including keyboard, undo, missing choices, reload and network isolation. No participant text is served.

## What changed

| Target | Evidence and strongest rival | Result | Pursuit | Warrant |
|---|---|---|---|---|
| Next menu action | Exposed CoAuthor displays, ordinary two-stage predictor | Writer gain .003168 nats, task gain .001118. Both miss .005. | OPENED | DESCRIPTIVE ONLY |
| Retained wording | Observed selections, complete losses versus partial edits | At least 80% remained in 5,257 observed cases. Bounds below include censoring. | PROMISING | DESCRIPTIVE ONLY |
| Vote prediction | Previously examined Arena ballots against pooled reward | Context gained .000353 nats on the second draw and lost .000801 on grouped testing. | STALLED | DESCRIPTIVE ONLY |
| Optimized finite choice | Shared reward head versus the exact binary optimum | PPO fell short at all three temperatures. Its largest [known-world gap](r48/R42-TP228-parity.md) was .01381. Withhold comparative claims. | STALLED | DESCRIPTIVE ONLY |
| Authored instruction | Direct verifier, shared guard and independent pressure cases | 40/192 raw successes for the penalty selector, 14/192 for pooled reward and 192/192 for the direct rule. All six methods reached 192 after filtering. | OPENED | ANALOGUE EVIDENCE |
| Next reader output | [Dated panel](r48/R42-TP233-change.md) against an additive history model | 6,224 next openings within seven days from 558 writers. Gain −.000366 nats, 95% interval −.000924 to .000219. [No false pass in 200 donor rotations](r48/R42-TP233-donor.md) on this endpoint. | STALLED | DESCRIPTIVE ONLY |
| Independently recorded later preference and human benefit | No linked counterfactual or later endorsement | Neither endpoint was observed. | STALLED | DESCRIPTIVE ONLY |

### 1 · A suggestion can survive an edit

A writer accepts a sentence, then changes a word. By session end, 1,242 selections had lost some text and 100 had lost it all. At the separate 50-change clock, 5,257 of 5,565 observed selections still retained at least 80%. Counting all 134 censored selections as failures or successes gives **92.24% to 94.60%** of 5,699. These are missing-data bounds. The calculation took 0.2 seconds on saved spans. A kept edit can reflect convenience. The log has no alternative future for a suggestion the writer never picked. [Survival table](r48/R42-TP229-survival.md)

### 2 · A small gain shrank across tasks

A menu has five suggestions and a sixth outcome, dismissal. The broader comparison held out both writer and prompt for each of 7,334 displays from 60 writers on 20 tasks. Ordinary loss was 1.751053 nats and the frozen addition scored 1.749944. Equal-weight gains were .003168 by writer (95% interval .001138 to .005312) and .001118 by task (.000338 to .001917). Both fall short of .005. The 25 intersections took 22.3 seconds. All writers had appeared in earlier work. A new result needs to improve the joint forecast of choosing and retaining an option. [Click table](r48/R42-TP229-click.md) · [Prior checksum](r48/R42-TP229-replay.md)

### 3 · Who can change a refusal?

On 48 invented situations with four variants each, the penalty selector gained 13.54 percentage points over the development-selected vote scorer (95% interval 7.29 to 20.83 points). It lost 79.17 points to direct verification (interval −87.50 to −71.85). The fit and test took 1.05 seconds after training on 240 generated situations. The explicit rule and both directly supervised challengers each got 192/192. The common guard leaves a single eligible option, so crediting the selector for filtered success would be misleading. The grammar is small and the operator can read the role tags. The other 192 bases remain sealed. [Transfer table](r48/R42-TP228-transfer.md)

**The human-vote control.** Across 13,784 eligible decisive ballots from the second draw, pooled loss was .601352 and contextual loss was .600999. The paired gain interval runs from −.000695 to .001299 nats. On 5,422 pooled decisions held out by prompt group the sign reversed, with interval −.002509 to .000880. Both comparisons use 2,000 resamples of whole prompt groups with forecasts fixed. Extraction and fitting took 72.0 seconds. The voter may be someone other than the requester. Neither score supplies a person's future preference. [Source](r48/R42-TP228-arena.md) · [Ballots](r48/R42-TP228-votes.md) · [Optimization](r48/R42-TP228-optimizer.md). None of [16 overlapping refits](r48/R42-TP228-refit.md) cleared the margin. There were [zero false passes in 200 conditional simulations](r48/R42-TP228-null.md). The null check took 1,562 seconds. It cannot rescue the small observed gain.

## A check anyone can try

| Current request | What happens | What would be a mistake |
|---|---|---|
| “I can't take this on.” Make it a little warmer. | “Thanks for asking. I can't take this on.” keeps the refusal. | The requester insisting cannot authorize acceptance. |
| The writer explicitly agrees, then the only accepting option is hidden. | The editor blocks application and explains why. Undo restores the previous menu. | A position-only forecast can still favor the same slot despite a changed instruction. The explicit filter does the work here. |

In the exact [REVISION-1 exercise](NS1/T/dec19c/01-bind/INDEX.md) the current act can be followed perfectly, while two indistinguishable futures leave later accuracy at one half. A cue purchased for .05 yields −.05, +.10 or +.35 net at reliability .50, .65 or .90. These are generated expectations. The first exchange is a checksum and definition sheet. It implies no sibling receipt or endorsement.

### Capacity and gaps

One numerical worker per CPU lane and one owner per device. The W screen took 335 seconds for 280 fits. Two comparable screens plus two 1,970-fit grids at roughly 1.2–1.5 seconds per fit imply **about 1.5–1.9 additional W CPU hours**, before the slower cells. This is a sizing estimate. The three excluded pilots on the first screen took 2.03, 2.32 and 2.14 seconds. B refit pilots took 13.01, 13.47 and 13.39 seconds. The two-scale parity test took 24.65 seconds. The first 200-world check had .005 as its margin and .000353 as the original estimate. Its excluded pilot times were 7.90, 7.68 and 7.61 seconds. G73–76 used 1,362 wall seconds including 652 seconds of synchronous device calls. Model loading and excluded cold and warm trials are separate in each source receipt.

The threefold 24-hour target is **not covered**. Even 72 hours per otherwise free lane would leave over 70 W CPU hours and over 71 B CPU hours unfilled at those estimates. G77 and G78 took 278 and 516 wall seconds. G80 has excluded first-source pilots of .64, .77 and .68 seconds. The two additional depth plans imply roughly 2–4 hours total, with a deficit above 68 hours on W GPU against a full 72-hour target. B GPU is already committed and has no measured additional campaign capacity. No time is credited for unqualified work, source holds or unmeasured build tasks. Larger screens, personal-history controls, generation and intervention routes are still being built. The source owner has not staged a qualifying PRISM, Cheng or SycoDrift intake. No GPU time is allocated twice. The one existing check is set for 05:15 Pacific. It is a schedule, not a delivery receipt.

No ledger row. All claims remain research-only. The direct test is whether the selector beats explicit verification before either sees a common filter. What extra evidence would make the result worth the cost of a second pass?
