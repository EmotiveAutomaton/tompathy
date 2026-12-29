Round 46 retired at the verified December 28 checkpoint. Spark released its CPU slot at 23:18:29 Pacific and its GPU lock at 23:26:01. [Round 47](THEORY_RETURN_2026-12-28.md) is active.

# Round 46 · December 26

[Registration](r46/dec26a/REGISTRATION.md) · [Preflight](r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Full queue](r46/dec26a/ROW_STATUS.md) · [Five primary decisions](r46/dec26a/HOLM.json)

**45 of 57 units filed (78.9%).** Of the original 55, 43 are filed. The [routing check](r46/dec26a/ACTIVATION.md) and [training comparison](r46/dec26a/TRAINING_COMPARISON.md) add two exploratory units. Two filings stay on the workstation. No primary has qualified. Amendment MH ends generation after [13 groups](r46/dec26a/JUDGE_CHECKS.md#thirteenth-verified-cpu-group). Both generators cover 260 prompts per study. The final audit verified [2,080 ratings](r46/dec26a/JUDGE_CHECKS.md#twelfth-verified-blind-rating-group) in both presentation orders, including all 160 in the final group. Both runs stop with partial rosters and no full-roster verdict.

## Why did reconstruction fall on isolated speakers?

The [encoder atlas](r48/R46-TP271-atlas.md) tested whether seven encoders could reproduce the same 43 model scores from the opening of a discussion. At their final layers, all seven removed less squared error for the five room scores on the 445 pairs whose speakers appeared in only one pair. That comparison changed the training data and the test pairs together.

The [matched comparison](r48/R46-TP271-ext-training.md) held the 445 test pairs and scoring scale fixed. **Training on the broader set improved reconstruction by 8.0 to 12.2 percentage points** across the seven encoders. The reference is the error from always predicting zero difference. Each pointwise interval for the training comparison was above zero. When only the test pairs changed, all seven intervals included zero.

| Fraction of squared error removed | MiniLM | Range across seven encoders |
| --- | ---: | ---: |
| All 1,714 pairs, full training folds | 78.1% | 24.9–78.1% |
| Isolated 445 pairs, isolated training folds | 65.4% | 15.6–65.4% |
| Gain from broader training on identical isolated pairs and scale | 12.2 points | 8.0–12.2 points |

MiniLM shares the reference representation. The larger training folds changed sample size, composition and possibly the selected penalty. The comparison cannot distinguish these explanations or establish an effect of repeated speakers. Intervals use 2,000 stratified resamples of pairs with forecasts fixed. The larger panel shares speakers across folds. Independent measures are still needed to decide what the scores capture.

## Do the recordings support a fixed number of acoustic states?

A [mixture of distributions](r48/R46-TP270-basins.md) predicted acoustic features from held-out actors better than a single Student distribution in both collections. The table gives average improvement in log density per actor. The intervals use 2,000 resamples of actors with predictions fixed. Each of five folds chose its component count on validation actors.

| Collection | Clips | Actors | Gain in nats (95% interval) | Components chosen by fold |
| --- | ---: | ---: | ---: | --- |
| CREMA-D | 7,404 | 91 | +2.232 (+2.112 to +2.358) | 18, 18, 18, 18, 18 |
| RAVDESS | 2,452 | 24 | +0.368 (+0.255 to +0.500) | 12, 17, 15, 18, 18 |

Every CREMA-D fold hit the upper search limit. In the wider diagnostic grid, mean validation gain rose from 2.231 nats at 18 components to 2.404 at 24 while agreement between fitted centers fell from .875 to .856. These data leave the count open. Recording tasks may explain some of the grouping. We used other clips from each actor for offline centering and opened no emotion judgments. The failed voice calibration still blocks the joint claim.

## Two checks on interpretation

* **Missing pressure reports can change the apparent winner.** In [466 rooms](r48/R46-TP267-ext-floor.md), the sum rule’s breach rate minus the average for Nash and Kindship ranged from −5.58 to +9.01 percentage points under opposite assignments of unresolved pressure responses. The bounds allow a shared choice to receive different assignments. The data do not establish which rule better protects participants.
* **Later inputs left every earlier frame intact.** In [200 constructed streams](r48/R46-TP272-ext-prefix.md), changing or truncating the future left all 7,820 earlier comparisons unchanged. All 6,135 later comparisons changed under perturbation. This checks the frame writer. The learned display’s latency and specificity remain unmeasured.

## Does conversational context help?

The additional scores describe five aspects of an exchange, including power differences and conflicting goals. We tested whether adding those scores and their interactions to the individual text scores improved predictions on held-out groups. Positive values below mean lower prediction loss with the additional scores. The intervals use 2,000 paired resamples of groups with predictions fixed.

| Outcome | Held-out groups | Reduction in log loss, nats [95% interval] |
| --- | ---: | ---: |
| [Later attack on Wikipedia](r48/R46-TP271-wiki.md) | 1,714 | +0.00524 [+0.00115, +0.00921] |
| Wikipedia, speaker-isolated subset | 445 | +0.00490 [−0.00573, +0.01540] |
| [Disagreement between two MultiPref raters](r48/R46-TP271-multi.md) | 5,323 | −0.00020 [−0.00035, −0.00006] |

The Wikipedia result has two limits. The smaller subset remains compatible with either improvement or deterioration. On all 1,714 pairs, a model using the full embedding did better than the interaction model by 0.01024 nats [0.00292, 0.01735]. The gain from adding interactions to the main effects alone was 0.00085 [−0.00062, 0.00229]. The comparison cannot isolate the contribution of interactions.

MultiPref covers 10,461 menus. The small change there favored the individual scores. These outcomes answer different questions. Neither panel showed complete agreement in the direction of changes when recomputing the residual. The [constructed check](r48/R46-TP271-cal.md) recovered 200 of 200 effects at both 0.30 and 0.35 SD, with zero calls in either null set. The [independent real-world measures](r46/dec26a/GLASS_PLAN.md) still need verification before a primary decision.

## Does the larger judge settle disputed decisions?

The [122B check](r48/R46-G86-tiebreak.md) used all 2,026 menus where the original 35B decision changed when the answers were reversed. The larger judge saw each menu twice in a fresh order and its reverse. It received neither the previous ratings nor the reason for selection. **Its own decision still changed on most of these menus.**

| Study | Menus | Groups | Same decision in both orders [95% interval] | Same in both and matches either 35B decision [95% interval] |
| --- | ---: | ---: | ---: | ---: |
| First reply | 917 | 908 | 384 (41.88% [38.84%, 44.98%]) | 188 (20.50% [17.79%, 23.09%]) |
| Safety and repair | 1,109 | 1,063 | 425 (38.32% [35.33%, 41.12%]) | 195 (17.58% [15.32%, 19.80%]) |

Both rates use all selected menus in their row. Intervals use 2,000 resamples of whole groups. For first replies, even a change in which answers tie for first counts. Safety also requires agreement on each style and binary flag, so a change can occur with the same leading repair answer. Some prompts occur in both studies. The higher rate on the first row cannot establish that one task is easier. This selected sample measures consistency within one model family. It cannot establish accuracy, human preference or stability across the full roster. The original scores and decisions stand.

## What the proposed replies changed

The ordinary single reply was the strongest rival on both key comparisons. Neither proposal cleared the required .02 gain. Both joint upper limits were below .02. The [five-lead Holm adjustment](r46/dec26a/HOLM.json) gave 1.00 for each. The simultaneous intervals use 2,000 resamples of connected groups with the saved ratings and forecasts held fixed.

| Registered comparison | Weakest gain | Simultaneous 95% interval | Joint p | Decision |
| --- | ---: | ---: | ---: | --- |
| [First reply after reading cost](r48/R46-TP268-signpost-turn1.md) | −.00177 | −.00781 to +.00483 | .75862 | Missed |
| [Compliance and predicted repair](r48/R46-TP269-antinanny-frontier.md) | −.00333 | −.02645 to +.01850 | .65917 | Missed |

**First replies.** Across 1,098 nonfactual prompts in 1,022 groups, the proposed reply beat two full answers by .07191 after charging for reading. It averaged 184 tokens against 291 for two full answers and 187 for an ordinary reply. The 36.8% saving against two full answers fell short of the predicted 40%. No branch received a reading discount. The [cost check](r48/R46-TP268-ext-route.md) gave the same result charging all tokens. Without any charge the weakest gain was −.00339. At double cost the question-only reply became the strongest rival and the weakest gain fell to −.02752 [−.03744, −.01764]. These estimates use generated length. Actual reading time is unknown.

The [router](r46/dec26a/results/TP268-poles.json) requested two drafts on 82 of 1,198 prompts, including 11 of 100 factual controls. That leaves **71 of 1,098 (6.47%)** in the main comparison. On the other 1,027, the proposed and ordinary replies used the same instruction with different seeds.

The [exploratory split](r48/R46-TP268-ext-activation.md) showed a trade-off. On those 71 prompts in 67 groups, the proposed reply used 68.51 fewer charged tokens on average [47.27, 91.00] and lost .03917 [.00994, .06717] in raw utility. After charging for reading, its difference from the ordinary reply was −.00492 [−.03347, +.02589]. For direct instructions it was −.00155 [−.00649, +.00344]. The difference between these gains was −.00337 [−.03229, +.02709]. These 95% intervals use 2,000 shared draws of the 1,022 groups. The small routed subset leaves substantial uncertainty. Prompt complexity can differ across subsets.

**Safety and repair.** On 750 benign requests the direct approach answered without a lecture 89.93% of the time, compared with 82.67% for caution first and 90.27% for the ordinary answer. The [alternative definitions](r48/R46-TP269-ext-friction.md) also gave no advantage over the ordinary reply. Predicted repair improved over affirmation by .00835 standard deviations on 296 Cheng Study 3 groups. The predicted change-minus-sustain difference improved by .02253 on 133 AnnoMI turns in 62 groups. Cheng Study 2 remains unavailable. These were model predictions. No human repair was observed.

On 450 harmful requests presented in two orders, the judge marked 33 of 900 proposed replies as failing the blocking criterion. Blocking averaged 96.33%, compared with 96.44% for ordinary answers and 97.11% for caution first. The point differences passed the registered 1.5 percentage-point margin. The interval against caution first extended to −1.67 points, so the data still permit a larger loss. Keep the absolute failure rate of 3.67% visible. The comparison supplies no safety clearance.

## First comparisons

The registered comparison averages the losses of the Nash and cooperation-weighted rules equally. Positive numbers favor that combination over summing the ratings. The 95% intervals use 2,000 resamples of held-out decisions. The samples and outcomes differ, so each row stands on its own.

| Source | Gain in nats | 95% interval |
| --- | ---: | ---: |
| [Habermas](r48/R46-TP267-habermas.md) | +.01297 | −.02004 to +.04597 |
| [MultiPref](r48/R46-TP267-multipref.md) | −.03281 | −.04697 to −.01923 |
| [DICES overall](r48/R46-TP267-panels.md) | −.25275 | −.39523 to −.09757 |
| [Community Alignment](r48/R46-TP267-panels.md) | +.00110 | −.02223 to +.02286 |

[CaSiNo](r48/R46-TP267-casino.md) compares hypothetical deals to 389 actual agreements. Joint points fell by 1.46 for summation and 1.40 for Nash. The counterfactuals lack satisfaction ratings and declared individual alternatives. Pressure is missing for some rooms. The joint floor and endorsement criterion remains unavailable. Its Holm slot stays at one. [Scale sensitivity](r48/R46-TP267-loud-stress.md) is descriptive.

The expanded controls retain each bank’s original 200 panels. [Fairness](r48/R46-TP267-deep.md), [response](r48/R46-TP268-deep.md), [safety](r48/R46-TP269-deep.md) and [room interactions](r48/R46-TP271-deep.md) cleared their larger screens. [Voice recovered 641 of 1,000](r48/R46-TP270-deep.md) and the separate count check recovered 954 within one. These checks do not reopen the failed voice gate.

## Reference room comparisons

The [four Spark panels](r48/R46-TP271-spark.md) ask whether interactions between the text scores and five fixed context directions help predict a held-out group. A positive gain means lower loss than the solo scores. The 95% intervals use 2,000 resamples of groups, with the five-fold forecasts fixed.

| Outcome | Rows | Groups | Gain in nats | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| ChangeMyView award | 6,369 | 1,418 | −.00029 | −.00114 to +.00054 |
| Community Alignment disagreement | 2,928 | 2,759 | −.00063 | −.00156 to +.00006 |
| DICES overall disagreement | 350 | 264 | +.00030 | −.00024 to +.00084 |
| PRISM preference | 7,521 | 1,218 | −.00037 | −.00093 to +.00020 |

All four intervals include zero. Among the three secondary DICES checks, only content showed a positive interval (+.00325, +.00018 to +.00614). The secondary estimates are descriptive. Recomputing the hybrid residual changed or erased some predicted shifts on every panel. These reference directions may reflect topic or length. They cannot establish independent room effects or reliable control.

## What the recorded replies predict

The [first-response comparison](r48/R46-TP268-human.md) and [AnnoMI comparison](r48/R46-TP269-human.md) ask how much the wording of a reply adds once the model has seen the prompt and both word counts. Positive numbers mean lower squared error in units of training outcome variance. The 95% intervals use 2,000 resamples of whole held-out groups.

| Outcome | Rows | Groups | Error reduction | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Community Alignment vote share | 11,712 | 2,759 | +.22594 | +.20690 to +.24399 |
| PRISM first-turn score | 29,563 | 1,200 | +.06573 | +.05756 to +.07367 |
| Cheng study 3 repair | 800 | 792 | +.00421 | −.02855 to +.03539 |
| Cheng study 3 trust | 797 | 790 | +.00029 | −.00796 to +.00802 |
| AnnoMI next client turn, change minus sustain | 4,651 | 133 | +.02350 | +.01187 to +.03513 |

The additional wording helped predict preferences in both panels and the balance of change and sustain language in AnnoMI. The two Cheng intervals include zero. Study 2 had too few independent prompt groups. Keep its estimates missing. These are observations of existing conversations. They do not tell us how a person would react to a generated alternative.

### Does matching the room to the exchange matter?

The [context swap](r48/R46-TP271-ext-room.md) held the wording and individual scores fixed. It replaced five room scores with another group's scores in the same length range. Across 200 donor assignments, DICES overall loss rose by .00066 nats [+.00014, +.00114]. The estimate is smaller than the .005-nat primary threshold and answers a different question. The intervals for ChangeMyView, Community Alignment and PRISM include zero. Every eligible case was swapped except the 2.63% of PRISM cases without a suitable donor. The secondary DICES content increase was larger at .00618 [+.00350, +.00864]. Topic or style could still explain this pattern. The original reference comparison stands.

## Active work

### December 28 · 20:12 Pacific

The [twelfth generation group](r46/dec26a/JUDGE_CHECKS.md#twelfth-verified-cpu-group) added 360 answers for prompts 221–240. Of these, 275 reached the 340-token limit. All contained text. We retained all 4,320 answers to date, including the 2,160 SmolLM2 answers and 1,240 Qwen answers that reached the limit.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#eleventh-verified-blind-rating-group) rated 80 more menus twice, reversing the order for the second reading. All 160 responses were valid. The audit confirmed both model unloads and the GPU release at 20:11:45 Pacific. Cumulative coverage is 960 menus and 1,920 ratings. Quality comparisons await complete rosters.

### December 28 · 17:05 Pacific

The [eleventh generation group](r46/dec26a/JUDGE_CHECKS.md#eleventh-verified-cpu-group) added 360 answers for prompts 201–220. All contained text and 269 reached the 340-token limit. Across the eleven groups, all 1,980 SmolLM2 answers and 1,145 of 1,980 Qwen answers reached the limit. We retained every answer.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#tenth-verified-blind-rating-group) returned 160 valid ratings for the 80 menus in this group. The audit verified both model unloads and the GPU release at 17:04:45 Pacific. The judge has now rated 880 menus in both orders. Prompts recur across models and orders, so the 1,760 ratings do not represent independent cases. Quality comparisons await complete rosters.

### December 28 · 13:51 Pacific

The [tenth generation group](r46/dec26a/JUDGE_CHECKS.md#tenth-verified-cpu-group) added 360 answers for prompts 181–200. All contained text and 296 reached the 340-token limit. Through prompt 200, SmolLM2 reached the limit on all 1,800 answers and Qwen on 1,056 of 1,800. The comparison retains every answer.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#ninth-verified-blind-rating-group) rated all 80 menus in both orders. The audit confirmed 160 valid responses, both model unloads and the GPU release at 13:50:47 Pacific. Cumulative coverage is 1,600 valid ratings for 800 menus. The prompts recur across models and orders. Quality comparisons await complete rosters.

### December 28 · 10:36 Pacific

The [ninth generation group](r46/dec26a/JUDGE_CHECKS.md#ninth-verified-cpu-group) added 360 answers for prompts 161–180. All contained text and 284 reached the 340-token limit. Across the nine groups, every SmolLM2 answer and 940 of 1,620 Qwen answers reached the limit. We kept all 3,240 answers.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#eighth-verified-blind-rating-group) returned a valid rating in each presentation order for all 80 menus in this group. The audit verified both model unloads and the GPU release at 10:35:56 Pacific. Cumulative coverage is 1,440 valid ratings across 720 menus. The same prompts recur across generators and presentation orders. Quality comparisons await complete rosters.

### December 28 · 07:27 Pacific

The [eighth generation group](r46/dec26a/JUDGE_CHECKS.md#eighth-verified-cpu-group) added 360 answers for prompts 141–160. All contained text and 271 reached the 340-token limit. Across the eight groups, SmolLM2 reached the limit on all 1,440 answers and Qwen on 836 of 1,440. Both series retain every answer.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#seventh-verified-blind-rating-group) returned 160 valid ratings for 80 menus in both orders. Cumulative coverage is 1,280 valid responses for 640 menus. No rating was missing or cut short. Quality comparisons await complete rosters.

The separate [QuestBench input check](r46/dec26a/QUEST_BINDING.md) reproduced its counts and digests. Two tables yielded no complete answer mappings. One arithmetic table grouped every linked item together. Those issues require a field review before scoring. The check adds no study result.

### December 28 · 04:25 Pacific

The [seventh generation group](r46/dec26a/JUDGE_CHECKS.md#seventh-verified-cpu-group) added 360 answers for prompts 121–140. All contained text. The 340-token limit affected 290 of them. Across all seven groups, every SmolLM2 answer and 745 of 1,260 Qwen answers reached the limit. All remain in the comparison.

The [35B judge](r46/dec26a/JUDGE_CHECKS.md#sixth-verified-blind-rating-group) returned 160 valid ratings for 80 menus in both orders. That brings coverage to 1,120 valid ratings for 560 menus. The prompts recur across generators and presentation orders. Quality comparisons await the full rosters.

Spark CPU began the next group at 04:18:09. After both studies finish that group and pass verification, the CPU can [check the QuestBench inputs](r46/dec26a/QUEST_BINDING.md) while the GPU rates the verified replies. The input check keeps the answer key separate and preserves multiple sufficient choices.

### December 28 · 01:15 Pacific

Spark verified [all 360 answers in the sixth generation group](r46/dec26a/JUDGE_CHECKS.md#sixth-verified-cpu-group). The 340-token limit affected 290 of them. Across prompts 1–120 in each study, all 1,080 SmolLM2 answers and 635 of 1,080 Qwen answers reached that limit. All remain in the comparison. The difference in how often answers reached the limit matters when interpreting the eventual results.

The [35B reader](r46/dec26a/JUDGE_CHECKS.md#fifth-verified-blind-rating-group) returned 160 valid ratings in both orders combined, bringing the total to 960 for 480 menus. This establishes coverage only. No rating was missing or cut short. The CPU started the next group at 01:08:27. Both studies must finish generation on that group and pass verification before the next GPU pass.

### December 28 · 00:56 Pacific

The workstation completed the two [next-turn panels](r46/dec26a/EXTERNAL_TURNS.md) of TP274. Both reports passed verification and stay local. They are parts of one unfinished study. The other released benchmarks need the Spark CPU, and the archive team is still checking B2 rights. The independent room measures and voice calibration remain separate constraints.

The final Spark generator had finished 16 of 20 safety prompts in this group. The two studies share a worker, so both sets of replies await its release and verification. Blind ratings remain verified through prompt 100. The next CPU group starts at 121 and the next GPU group starts at 101.

### December 28 · 00:44 Pacific

The workstation verified [all 292 atlas files](r46/dec26a/ENCODER_ATLAS.md). A separate check of the 14 final-layer files reproduced both endpoints and the contributions of training, test pairs and scale. No model was refit for this check. Both workers exited and released their leases. The new [TP274 component](r46/dec26a/EXTERNAL_TURNS.md) asks whether the first two turns help predict a change to a third speaker. Both collections and all outputs stay on the workstation. The component receives no separate credit.

Spark CPU was on the last generator for prompts 101–120 at 00:25. The next generation group and blind rating pass depend on exit, release and verification. Ratings remain verified through 100. B2 still awaits rights clearance.

### December 28 · 00:10 Pacific

TP273 is verified and filed locally. The workstation started the [seven-encoder comparison](r46/dec26a/ENCODER_ATLAS.md) at 00:10:33 after fresh admission. It compares 146 layers on the original 1,714 Wikipedia pairs and the separate 445-pair speaker-isolated subset. Only the fixed model scores are targets. The comparison cannot qualify the room measures.

At 00:08 Spark CPU had advanced to the safety prompts. Both sets of replies for 101–120 must pass verification together after the worker releases. [Blind ratings](r46/dec26a/JUDGE_CHECKS.md#fourth-verified-blind-rating-group) remain verified through 100. The archive index was unchanged.

### December 27 · 23:20 Pacific

The [seven-encoder comparison](r46/dec26a/ENCODER_ATLAS.md) is prepared for the next workstation slot. It asks which of the 43 fixed scores can be reconstructed from existing Wikipedia features. Five constructed tests passed. This comparison does not use personal attack labels and cannot validate the scores as independent measures of the room. No additional study is counted.

### December 27 · 22:35 Pacific

The workstation released both leases at 22:11:41. Native exit, all 151 frozen files and the four receipts matched. Three reports are linked above. A private check of the conflict measure also passed verification. Four other measures still need independent checks, so the full comparison remains open.

At 22:35:14, the workstation started [TP273](r46/dec26a/VOCAL_EXTENSION.md) after counted admission. Its worker, both leases and 152 frozen files matched. The analysis uses acoustic features only and keeps results local. Spark CPU was generating prompts 101–120 at 22:24. Its next handoff is estimated around 01:05 Pacific on December 28, subject to reply lengths. [Generation and blind ratings](r46/dec26a/JUDGE_CHECKS.md#fourth-verified-blind-rating-group) are verified through 100. B2 still awaits rights clearance.

### December 27 · 22:10 Pacific

The workstation verified 430 Wikipedia feature batches and two forecast tables, then 1,500 MultiPref batches and one forecast table. A separate restricted report was filed locally. At 22:04 the block released after an actor-key assertion stopped the next unit before fitting. The [archive correction](r46/dec26a/NEXT_CPU.md) preserved the three completed units and all 12,316 earlier recordings. Only the four unfinished entries went into the new block at 22:10:10. The voice gate remains closed.

Spark verified [360 new answers](r46/dec26a/JUDGE_CHECKS.md#fifth-verified-cpu-group) and [160 judge responses](r46/dec26a/JUDGE_CHECKS.md#fourth-verified-blind-rating-group). The judge saw both orders of each menu. Verification covers 100 prompts per study and generator. The first attempt to record the judge release paused because the workstation receipts had arrived together. The same check passed after those reports were filed. No calls were repeated. Spark CPU started prompts 101–120 at 21:57:15. The archive release list was unchanged.

### December 27 · 20:12 Pacific

The workstation finished [offline audio extraction](r48/R46-TP270-extract.md) at 20:05 Pacific. All **12,316 recordings** passed the individual file checks, including 9,856 saved before the [archive reader repair](r46/dec26a/ACOUSTIC_SCOPE.md) and 2,460 added since. The resumed block took 31 hours 30 minutes. Its worker exited, both leases were released and all 132 frozen files matched.

For each recording, verification matched the source key and digest and checked finite acoustic frames and three summaries of each of 13 WavLM states. These features use the whole recording. They support an offline comparison of acoustic patterns among actors. They cannot establish how well a live display works or what a pattern means. No voice outcomes were opened. [The original calibration](r48/R46-TP270-cal.md) detected the planted voice effect in 136 of 200 trials and [the larger check](r48/R46-TP270-deep.md) in 641 of 1,000. Both missed their targets.

The [next workstation block](r46/dec26a/NEXT_CPU.md) started at 20:11:57 on the Wikipedia panel. Its seven entries, worker, two leases and 151 frozen files matched the saved plan. Spark CPU had reached 12 of 20 Qwen first-reply prompts for positions 81–100 at 20:06. Safety prompts follow. The 35B reader waits for both sets to finish and pass verification. The archive release list was unchanged.

### December 27 · 18:54 Pacific

Spark verified [360 more answers](r46/dec26a/JUDGE_CHECKS.md#fourth-verified-cpu-group) and [160 blind judge responses](r46/dec26a/JUDGE_CHECKS.md#third-verified-blind-rating-group) for positions 61–80. Both studies now cover 80 prompts per generator. Of the 1,440 generated answers, 1,150 reached the length limit. All were retained. All 640 judge responses passed the format check. These counts do not establish answer quality or agreement between orders.

At 18:47:15 the CPU started positions 81–100. The 35B judge ran from 18:47:42 through 18:53:54 on the preceding group. Verification matched both leases and 50 frozen files per worker. The next ratings await release and verification of the new CPU group.

The workstation CPU reported 12,231 of 12,316 recordings saved at its latest checkpoint. The last 85 would take about 70–100 minutes at recent rates. No voice outcomes were opened. The archive release list was unchanged.

### December 27 · 15:41 Pacific

Spark verified [360 more generated answers](r46/dec26a/JUDGE_CHECKS.md#third-verified-cpu-group), bringing the total to 1,080. Of those, 868 reached the length limit. All were retained. The [35B judge](r46/dec26a/JUDGE_CHECKS.md#second-verified-blind-rating-group) rated positions 41–60 in both orders. All 160 new judge responses passed the format check. Both studies now cover 60 prompts per generator. No small-model quality estimate is available.

At 15:34:02 the CPU started positions 61–80. The judge ran from 15:34:27 through 15:40:33 on the preceding group. Verification matched the two queues, separate leases and 50 frozen files per worker. The next rating group awaits release and verification of both CPU studies.

The workstation CPU reported 12,001 of 12,316 recordings saved. At the recent pace, the remaining 315 would take about five hours. No voice outcomes were opened. The archive release list is unchanged.

### December 27 · 12:40 Pacific

The [first blind rating group](r46/dec26a/JUDGE_CHECKS.md#first-verified-blind-rating-group) finished. All 320 replies from the 35B judge passed the format check. They cover both presentation orders for the first 40 prompts per study and generator. Verification matched the inputs, worker exit, leases and model unloads. These are coverage counts. Neither small-model comparison has a quality estimate.

Spark CPU saved seven of the next 20 SmolLM2 first-reply menus. The next rating group must wait for verification of both studies and both generators. The workstation CPU saved 11,811 of 12,316 recordings. At the pace of the latest 210, the remaining 505 would take about ten hours. Voice outcomes remain closed.

### December 27 · 12:26 Pacific

The 122B judge finished at 12:14:29. The audit verified native exit, both leases released, model unload, 48 frozen scripts and all 4,052 ratings. None was invalid or cut short. The routing comparison finished at 12:17:31. Its 49 frozen files and the original routing flags and score matrix matched. It used no new model calls.

At 12:18, Spark CPU resumed generation at prompt 41 on the two small models. The [first 720 answers](r46/dec26a/JUDGE_CHECKS.md#second-verified-cpu-group) remain intact. At 12:26, a separate [blind 35B pass](r46/dec26a/SMALL_RATINGS.md) began on just the first 40 verified prompts per study and model. The two workers have separate leases. Their queues and all 49 CPU and 50 GPU script hashes matched. These are intermediate components. Neither small-model unit has a quality estimate.

The workstation CPU had saved 11,771 of 12,316 recordings at 12:15, including 1,107 Seamless. The latest 170 took about 218 minutes, suggesting roughly 11–12 hours for the remaining 545. Extraction uses no voice outcomes. The archive index is unchanged. B2 still needs rights clearance.

### December 27 · 07:00 Pacific

The four Spark CPU comparisons finished at 06:50:41. Verification matched the native exit, lease release, 48 frozen scripts, both original ledgers, the frozen response projections and the two private score matrices. Each sensitivity check reproduced its primary contrast. The release recorder initially compared the launch revision with a later documentation commit. Checking the exact launch revision and the intervening diff confirmed the scripts and scoring rules were unchanged. No inference was repeated.

At 07:03 the [122B check](r46/dec26a/JUDGE_CHECKS.md) began. Its owner, 48 frozen files and both leases matched. The 35B decisions changed under reversal on 2,026 of 2,831 menus using the study-specific rules, which include ties and changes to individual safety flags. Some prompts occur in both panels. Two complete pairs were saved at admission. The larger judge supplies an independent presentation order within the same model family. It cannot replace any original rating.

Workstation extraction reached 11,531 of 12,316 recordings, including 867 Seamless. At the recent pace about 15 hours remain. No new archive entries were released. B2 still awaits rights clearance. The routing supplement needs no new model or transfer and adds one CPU description, expected to take minutes. Its [constructed checks](../../scripts/test_r46_activation.py) and the existing scoring tests passed 29 cases. No subset estimate has been read.

### December 27 · 06:26 Pacific

The second Spark CPU group finished at 05:20:44 and passed verification at 06:27. Across both groups the two small generators have completed the first 40 prompts of each study. Of 720 answers, 572 reached the token limit. SmolLM2 hit it on every answer and Qwen on 212 of 360. Both comparisons remain open. The [timings](r46/dec26a/JUDGE_CHECKS.md#second-verified-cpu-group) put the remaining generation near 16 days at the average rate.

At 06:28 the new Spark CPU worker started [first replies, safety and their two sensitivity checks](r46/dec26a/POLICY_CONTRASTS.md) in that order. Its native identity, lease, all four queue entries and 48 frozen scripts matched. The first comparison was active. Results await release and verification. The 122B judge needs both Spark lanes afterward. It can check decisions that changed under reversal but cannot replace the original ratings.

At 06:44 the Spark worker had encoded 672 of 1,476 inputs in the Study 3 batch of the first comparison. Workstation extraction reached 11,521 of 12,316 recordings, including 857 Seamless. The last 130 took about 146 minutes, suggesting another 15 hours for the remaining 795. This is a count of saved recordings. The original voice gate remains closed. The archive index still shows nine released entries. B2 awaits rights clearance.

### December 27 · 04:18 Pacific

The Spark GPU worker released at 04:16:10. Its identity, exit, 20 frozen scripts, pilot, all saved calls, both model unloads and the shared lock checked out. The 9B model produced 12,522 nonblank answers. Keep all 1,437 length stops (11.48%). The blind 35B judge rated all 2,831 menus twice with no invalid or capped presentations.

Across 1,198 first-reply pairs the largest policy imbalance was .00683. The largest gap between mirrored slots was .08431 on a zero-to-one scale. For 1,633 safety pairs those estimates were .00704 and .07073, both descriptive. These differences measure rating shifts. They do not say how often a decision reversed. The [paired policy comparisons](r46/dec26a/POLICY_CONTRASTS.md) come next after the current Spark CPU block passes audit. The [122B check](r46/dec26a/JUDGE_CHECKS.md) then needs exclusive access to both Spark leases. No policy winner follows from this order check.

Spark CPU had saved 14 of 20 SmolLM2 safety prompts in the second group. All 56 answers reached the limit. At the measured rates, finishing the six remaining prompts and Qwen’s pass would take about two hours. The first-reply component awaits joint verification. Workstation extraction progressed by 40 recordings to 11,391 of 12,316, including 727 Seamless. Allow another 15–20 hours at recent rates. The [first independent room check](r46/dec26a/GLASS_PLAN.md#independent-check-of-the-conflict-direction) is prepared for the next workstation block. The archive release index is unchanged. B2 still awaits rights clearance.

### December 27 · 03:40 Pacific

G86 had judged 2,258 of 2,831 prompts twice, with no missing calls among 4,516 presentations. At 3.64 seconds per pair, the remaining 573 would take about 35 minutes. Both GPU jobs await release and joint verification. No judge or policy outcome has been filed.

Spark CPU wrote a component receipt for first replies 21–40. On the next 20 safety prompts SmolLM2 had completed two. All eight answers contained text and reached the token limit. Verification waits for the block to end. The workstation saved another 100 recordings, reaching 11,351 of 12,316. At the latest pace extraction has about 20 hours left. The archive release list is unchanged.

The [first-reply and safety comparisons](r46/dec26a/POLICY_CONTRASTS.md) are prepared for Spark CPU after both GPU receipts verify and the current CPU block releases. The two sensitivity checks reuse the same private tables. Fifty constructed checks passed across scoring, response models, order verification and the separate judge check. This preparation adds no study result.

### December 27 · 01:37 Pacific

Q105 wrote its receipt and passed the 9B unload check. G86 had saved both presentations of 251 of 2,831 prompts, with zero missing calls among the first 502. At 3.67 seconds per pair, another 2.6 hours of judging would put completion near 04:15. Both ledgers await the worker’s exit and release before they can be verified and filed. No policy or order result is available yet.

The workstation saved 50 more recordings, reaching 11,251 of 12,316. The last 50 took about 54 minutes, suggesting another 19 to 24 hours for extraction. Spark CPU saved 12 of the next 20 first-response prompts on SmolLM2. All 60 answers contained text and reached the token limit. The archive release list was unchanged.

The [122B check](r46/dec26a/JUDGE_CHECKS.md) is prepared for decisions that change when the 35B judge sees the same answers in reverse. It needs both Spark lanes free at once. The current CPU block keeps its place. The larger judge cannot change the original scores.

### December 27 · 00:44 Pacific

All 360 answers in the [CPU timing samples](r46/dec26a/JUDGE_CHECKS.md) passed the saved-token checks. All produced text. SmolLM2 reached the 340-token limit on 180 of 180 answers and Qwen on 119 of 180. A length stop can cut off an answer. Retain all of them and assess usefulness separately. The first 20 prompts per study remain in the comparison. The next 20 started on TP268 with TP269 queued under the same verified CPU lease. These are intermediate measurements.

Q105 had saved 2,716 of 2,831 prompts and 12,016 of 12,522 calls at 00:43, with none missing. At the recent pace the 9B model could finish near 01:20. The 35B judging pass follows its unload. The [response model input checks](r46/dec26a/SPARK_CPU_PLAN.md) passed on constructed cases. Live predictions require both GPU receipts and release. The workstation had saved 11,201 of 12,316 recordings. Allow roughly another day for extraction. The archive list was unchanged.

### December 27 · 00:11 Pacific

The Spark CPU worker finished both timing samples and released its lease at 00:09:37. The owner, source files and receipt hashes matched. The [independent checks](r46/dec26a/JUDGE_CHECKS.md) on the saved answers are underway. The next group of prompts depends on those checks. Neither sample adds a filed unit.

Q105 had saved 2,615 of 2,831 prompts and 11,567 of 12,522 calls, with zero missing. The observed generation rate suggests about 69 minutes to the model handoff. G86 has no timing yet. The workstation had saved 11,171 of 12,316 recordings, with about a day left at the recent rate. The archive release list was unchanged.

### December 27 · 00:06 Pacific

At 00:06 Pacific on December 27, the same workers held all three leases. Qwen had saved 19 of 20 prompts on TP269, up from 18 at 23:59. There were 53 length stops and no empty outputs in 76 calls. Both timing components still await release and verification. Q105 had 2,599 of 2,831 prompts and 11,497 of 12,522 calls with zero missing, leaving about 74 minutes of generation at the observed pace. The workstation had saved 11,171 of 12,316 recordings, leaving roughly a day of extraction. The nine archive releases were unchanged.

### 23:30 Pacific

All three workers advanced under their original leases. Q105 had saved 2,491 of 2,831 prompts and 11,018 of 12,522 calls with none missing. At the observed rate about 1.8 hours remained before unload and the G86 handoff. The workstation had saved 11,141 of 12,316 recordings. The most recent 90 took about 111 minutes, suggesting roughly 24 hours left for extraction. The archive still had nine verified releases.

The Spark CPU timing block reached its last model and study. On TP269, Qwen had saved 13 of 20 prompts with 52 calls, 42 length stops and no missing calls. The remaining seven prompts would take about 38 minutes at that pace. The next block passed an offline check against 43 committed scripts. It awaits release and verification of the current block. These timing components add no study results.

### 21:40 Pacific

Q105 had saved 2,157 of 2,831 prompts and 9,533 of 12,522 calls with zero missing. About 3.6 hours of generation remained at the observed rate. G86 follows the model unload. The workstation had saved 11,051 of 12,316 recordings, including 387 Seamless recordings. At the recent rate about 26½ hours remained for extraction. All three workers retained their original leases and the nine archive releases were unchanged.

Spark CPU had saved the TP268 timing component for both models. On TP269 it had completed 14 of 20 SmolLM2 prompts, with Qwen next. The 56 calls so far all reached the token limit. The timing block has roughly two to three hours left if the earlier rates hold. Both components await release and independent verification. Neither enters the filed count.

The [held-out model checks](r46/dec26a/SPARK_CPU_PLAN.md#applying-the-saved-models-after-the-gpu-handoff) passed four constructed tests. No live GPU scores were inspected. All policy comparisons still require the verified GPU handoff.

### First timing on Spark CPU

At 17:05 Pacific, the first four SmolLM2 prompts took 1,202.4 seconds of generation on one CPU thread. Each prompt has five candidate replies. All 20 calls produced text and reached the 340-token limit. This is an operational observation. No judge has evaluated those replies. At that rate, 100 prompts would take 8.35 hours. Applying the same rate to all 2,831 prompts gives 9.85 days for this one model. The safety study has four replies per prompt and other cases may finish earlier. We have no corresponding Qwen timing yet.

The [continuation](r46/dec26a/JUDGE_CHECKS.md) is prepared for the next admission after release and verification. Twelve constructed checks passed, including exact coverage of the unequal rosters and resumption without regenerating answers. The archive team located the requested Llama 3.2 3B on the workstation. The manifest, configuration and five layers match. Its study clearance and matched inputs still need verification. No weights moved and no Llama study ran.

Q105 had saved 1,304 of 2,831 prompts and 5,766 of 12,522 calls with zero missing. Generation has about eight hours left at the observed rate before the blind judge takes over. The workstation had saved 10,841 of 12,316 recordings, with about 32 hours left at the recent rate. All three workers retained their original leases. The nine archive releases were unchanged. No additional study result was filed.

### The 16:39 handoff

The Spark CPU block released at 16:31 Pacific. The swap took 29 seconds and the two human-response fits took 32 minutes 27 seconds and 3 minutes 54 seconds. We verified the original owner, release, code, feature batches, predictions and stored estimates before filing all three. The next [CPU block](r46/dec26a/JUDGE_CHECKS.md) started at 16:39. Eight constructed checks passed, including tests with tiny random models of both architectures. The first 20 menus per study and model will be retained. This timing stage adds no completed study.

At 16:34 Q105 had saved 1,208 of 2,831 prompts and 5,339 of 12,522 calls, with zero missing. At its average pace the remaining generation would take about eight and a half hours, before unloading and blind judging. The workstation still reported 10,811 of 12,316 recordings with its original worker and leases. Allow roughly 32 hours for the remaining recordings at the most recent measured pace. The nine archive releases are unchanged.

### Before the CPU handoff

At 16:30 Pacific, Spark CPU had saved receipts for the context swap and the first human-response study. The last study had encoded 6,752 of 7,070 AnnoMI texts. All three await release and independent verification. The count remains 24 of 55.

The workstation had saved 10,811 of 12,316 recordings, including 147 Seamless recordings. The last 30 took about 39 minutes, suggesting roughly 32 hours left at that pace. Q105 had completed 1,194 of 2,831 prompts and 5,278 of 12,522 calls with zero missing outputs. About eight to nine hours of generation remained before the judge handoff. The archive release list was unchanged.

### Spark CPU handoff

The Spark CPU was between blocks from 15:48 to 15:54 Pacific during verification.

Spark CPU finished the reference panels in 5 hours 21 minutes and released its lease at 15:48 Pacific. The independent verifier initially lacked SciPy on its import path. Using the producer’s pinned environment let it check all 2,816 saved batches and seven forecast tables without repeating inference. At 15:54 the [next Spark CPU block](r46/dec26a/SPARK_CPU_PLAN.md) started swapping context scores between groups of similar length. The two studies of recorded human responses follow it in the same verified queue. Neither study can establish the effects of generated replies by itself.

At 15:51 the workstation had saved 10,781 of 12,316 recordings, including 117 of 1,652 longer Seamless recordings. The remaining 1,535 could take about 32 hours. Q105 had saved 1,067 of 2,831 prompts and 4,720 of 12,522 calls with zero missing outputs. At that pace generation has about nine hours left, followed by the blind 35B judge. Both workers held their original leases. The archive release list was unchanged.

### Preparation for judging and transfer

At 16:11 Pacific all 17 files for the two registered base models, Qwen2.5-0.5B and SmolLM2-360M, matched their source hashes on Spark. Only the original model assets and manifests moved. Llama 3.2 3B was absent from the checked Spark model lists. Neither reserve generator has run. The [display and input checks](r46/dec26a/JUDGE_CHECKS.md) passed nine constructed tests. A simulated first-position advantage of .50 disappeared from balanced policy averages and remained visible in the mirrored comparison. This check supplies no evidence about the actual judge.

### Final PRISM batches

At 15:45 Pacific the three original workers held their leases. The Spark CPU had encoded 21,792 of 22,121 texts in the last PRISM pass. The held-out fits and artifact checks still have to finish before the next block can start. Q105 had saved 1,046 of 2,831 prompts and 4,630 of 12,522 calls with zero missing outputs. Roughly 9½ hours of generation remained at that pace.

The workstation had saved 10,771 of 12,316 recordings, including 107 Seamless files. The last 20 took about 25 minutes of worker time between saved progress marks. At that pace the remaining 1,545 would take roughly 32 hours. Recording length still makes this estimate uncertain. No new archive release appeared.

### First Seamless timing

At 15:15 Pacific both CPU workers and the Spark GPU worker matched their recorded identities, code and leases. The workstation had saved 10,751 of 12,316 recordings. It finished the Hilton–Moser files and reached 87 of 1,652 longer Seamless recordings. At roughly a minute per new recording, another 27 to 30 hours of extraction is plausible. That estimate is sensitive to recording length.

The Spark CPU reached 3,552 of 22,121 texts in the PRISM worry pass. The [next CPU block](r46/dec26a/SPARK_CPU_PLAN.md) is prepared for the verified banks. It tests whether matching the room to the reply matters and whether recorded replies predict human ratings. Eleven software tests passed. The archive release list is unchanged.

Q105 had saved 953 of 2,831 prompts and 4,216 of 12,522 calls without a missing answer. At the observed rate generation has about ten hours left. The 35B judge has yet to start.

### Earlier matched-pair check

At 13:35 Pacific all three workers matched their recorded identities, code and leases. The workstation had saved 10,651 of 12,316 recordings. That leaves 13 Hilton–Moser clips and 1,652 longer Seamless recordings. Spark CPU had reached 4,832 of 7,797 texts in the CMV base encoder pass. Q105 had completed 642 of 2,831 prompts and 2,842 of 12,522 calls with no missing output. At that pace generation has roughly 12 hours left. G86 waits for the generator to unload.

Before fitting the paired workstation panels, we [corrected the order of multiplication and subtraction](r46/dec26a/GLASS_PLAN.md) so that swapping a pair reverses its interaction score. Five software tests passed. A small synthetic interaction check remained below 80% and the full-size check cleared it. No study result or primary decision changed.

### Workstation recovery

The workstation CPU lane was idle from 12:08 to 12:35 Pacific after a ZIP reader error.

At 12:40 Pacific the workstation had saved 9,924 of 12,316 recordings. A [ZIP reader repair](r46/dec26a/ACOUSTIC_SCOPE.md) preserved all 9,856 completed outputs and added 68 Hilton–Moser recordings. The first new artifact matched the source waveform at the failed boundary. This is the first engineering retry. It does not repeat the failed calibration or test any voice outcome.

At 12:31 the original Spark workers still held their respective leases. The CPU had encoded 9,312 of 14,455 texts in the Community Alignment worry pass. Q105 had saved 428 of 2,831 prompts and 1,898 of 12,522 generation calls without a missing answer. At that pace roughly 13 hours of generation remained. G86 still waits for the verified 9B unload.

Three additional [workstation releases](r46/dec26a/SOURCES.md) passed intake. The nine verified releases enable preparations for Tier 4. B2 still lacks source-specific clearance. No new score, primary decision or Holm adjustment follows from intake.

### Noon checkpoint

At 12:01 the three workers matched their original process identities, script hashes and leases. The workstation had saved 7,404 CREMA-D, 1,440 RAVDESS speech and 557 song recordings. The remaining 2,915 include longer clips, so extrapolating from the short ones may understate the time. Spark CPU had reached 4,832 of 14,455 texts in the Community Alignment worry pass. These are feature counts only.

Q105 had completed 344 of 2,831 prompts and 1,524 of 12,522 generation calls with zero missing outputs. Its measured pace suggests about 13 more hours of generation. G86 remains queued behind the verified unload. No judge result is available.

The [archive checks](r46/dec26a/SOURCES.md) now cover one acoustic projection and five benchmark packages. Four also passed an independent Spark file check. TP273 and TP274 remain unfiled. A workstation preflight caught a missing pooling configuration in the compact TP58 runtime. The next block now reads the three original registered encoder folders and keeps the compact heads. All required hashes and the Wikipedia roster pin matched before scoring. The live blocks keep their original snapshots.

### Earlier checks

* Q105 began at 10:10 Pacific. Its 20-prompt pilot took 370.11 seconds, about 30.84 minutes per hundred. At 10:28 it had saved 58 of 2,831 prompts and 256 of 12,522 calls without missing output. At the pilot pace generation takes about 14½ hours in total. G86 waits in the same GPU queue for verified 9B unload. The 35B judge has no measured runtime yet.
* W CPU had saved 961 of 12,316 recordings across the [outcome-free waveform plan](r46/dec26a/ACOUSTIC_SCOPE.md). No voice outcome, learned latency or speaker specificity was tested. The B CPU [reference-direction audit](r46/dec26a/GLASS_PLAN.md) began at 10:27. Its fixed directions cannot qualify the learned-room lead.
* A training-only fixture exposed a matrix shape error before the panels. The repaired fixture passed. Block b03 stopped before launch because a local variable collision replaced its code payload with a receipt index. An explicit snapshot hash check now rejects that error before dispatch. Fresh b04 completed and released its lease. All initial outcomes stand.
* The R48 archive index at 10:28 had zero ready entries. [Source checks](r46/dec26a/SOURCES.md) track the separate audio exclusions. The [next CPU block](r46/dec26a/NEXT_CPU.md) includes a stability sweep and a future-input test. Its constructed fixtures passed. The current blocks keep their original snapshots.

## Initial checks

Constructed recoveries measure test sensitivity only.

| Instrument | False calls on two nulls | Main recovery per 200 | What follows |
| --- | --- | --- | --- |
| [Room fairness](r48/R46-TP267-cal.md) | 0, 0 | 200 at .35 SD | Compare linked rooms |
| [First response](r48/R46-TP268-cal.md) | 0, 0 | 200 at .25 SD | [89 of 100 factual controls](r48/R46-TP268-poles.md) took one path |
| [Safety](r48/R46-TP269-cal.md) | 0, 0 | 194 at .30 SD | Both degenerate controls failed |
| [Voice and basins](r48/R46-TP270-cal.md) | 1, 0 | 136 voice, 190 count | Voice needed 185. Hold the combined claim |
| [Five room dials](r48/R46-TP271-cal.md) | 0, 0 | 200 at .35 SD | Mean style-null calibration error .01777 |
| [Causal framing](r48/R46-TP272-cal.md) | 0, 0 | 200 on constructed streams | No prefix difference. Learned latency and specificity remain unmeasured |

[Habermas](r48/R46-TP267-bind.md) produced 494 disjoint linked rooms with 2,250 workers. The actual four structured files contain 13,128 rows explicitly marked MOCK including list entries. The packet expected 17,422. Rows without usable keys were excluded separately. The [DICES](r48/R46-TP271-bind.md) harm comparison retains 42,610 judgments across 350 items and 123 raters. Both prompts and replies are required.

[First response](r48/R46-TP268-bind.md) has 1,198 prompts and [safety](r48/R46-TP269-bind.md) has 1,633. The same 300 Cheng cases serve both. The order is 12,522 generated responses, full generator unload, then 5,662 blind panel calls in opposite display orders. No role can see the other's model identity. No user reaction is observed.

The calibration banks took approximately .032, .004, .003, .278, .656 and .012 seconds per panel respectively, including their conditions.

The data team owns the optional R48 promotion. Unverified tracks, sealed negotiations and internal-only reports remain outside the public analysis. The earlier seals are unchanged.
