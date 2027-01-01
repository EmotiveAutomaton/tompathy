# Round 49 · December 30, 2026
## December 31 · 16:38 Pacific close

**Both CPU lanes are dry.** The workstation released at 16:26 Pacific and Spark finished its last verification at 16:38. Spark’s GPU released December 30 at 08:41. The workstation remains in Gear 1 with its GPU reserved. Spark remains in Gear 2. All [40 decisions](r49/dec30a/ROW_STATUS.md) are filed, with evidence for 18 units (45%) and 22 withheld. Nothing eligible remains.

**All [five primary comparisons](r49/dec30a/HOLM.json) were withheld.** The last speech calibration recovered 167 of 200 planted cases, short of the required 185, with zero false calls in 200 smooth cases. Supplying the directions in the earlier calibration had given 200/200. Learning them exposed a weakness. In all 33 misses, the only failed requirement was beating the smooth four-axis model on the ratio of adjacent to opposite directions. The [failure](r48/R49-TP287-cones-and-words.md) leaves the structure of real speech unresolved. Speech-to-text training, the continuous alternative and the live display stayed closed.

The [independent replay](r48/R49-TP291-limb-B1.md) reproduced all five primary decisions and [seven branch assignments](r49/dec30a/BRANCHES.json). The maximum numerical difference was 8.88 × 10⁻¹⁶. No qualified primary forecasts existed for the planned bootstrap. No fallback results, live measurements or human effect estimates were inferred from controls. The [closeout](r49/dec30a/CLOSE.md) gives each reason and distinguishes the earlier measured speech losses below from the withheld comparisons.


## December 31 · 16:22 Pacific checkpoint

**The workstation CPU is testing whether the method can learn speech patterns from known examples. Neither Spark lane has eligible work.** [17 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (42.5%). TP286, TP288 and TP289 remain withheld. The five primary comparisons are still open as a family.

**[Removing word cues cost predictive information](r48/R49-TP287-infoloss-audit.md).** Even with both the actors and their scripts held out, removing information predictable from upper speech layers cut accuracy for the intended emotion by about 24 percentage points on CREMA-D and 23 on SUBESCO. The earlier reduction in repeated-sentence similarity therefore came with a substantial cost on this task. The table gives clip accuracy.

| Held actors and scripts | Raw | Upper cues removed | Upper cues and formants removed | Changes within each clip |
| --- | ---: | ---: | ---: | ---: |
| CREMA-D · 7,404 clips | 62.49% | 38.44% | 32.75% | 55.63% |
| SUBESCO · 6,996 clips | 59.46% | 36.26% | 32.79% | 54.99% |

The [formant comparison](r48/R49-TP287-ext-formants.md) reused these predictions. Keeping vowel resonances improved accuracy both below and above the training median for movement, by 6.64 and 4.76 percentage points on CREMA-D and 3.63 and 2.82 on SUBESCO. The strata do not establish an interaction. On 72,878 listener votes, the CREMA-D change in log score for upper-layer removal was −0.0293 per actor on average (95% interval −0.0595 to +0.0009). The evidence about what listeners heard is less decisive. On the two external TESS speakers, all three alternatives lost log score to raw features for both training sources.

**Word counts predicted partner timing better than any audio-only arm** on the 4,982 segments with finished audio context from 26 components. This restriction excluded 7,462 of the 12,444 matched segments. All four paired intervals fell below zero. The closest arm used changes within a clip, with a mean log score difference of −0.0616 (95% interval −0.1188 to −0.0048). Combining words and voice remains untested.

The audit worker released both leases at 16:17 Pacific. All 260 frozen files matched. Studio and external predictions had separate hashes. The paired intervals were reproduced from fixed predictions. The new Gear 1 worker reached 16 of 200 [smooth and planted pairs](r49/dec30a/DISCOVERY.md) at 16:23. At that rate about three minutes of controls remained. The 16:22 check arrived. One check is scheduled for 16:28 Pacific. Whether the study proceeds to held speech depends on both controls. The workstation GPU remains reserved and Spark stays in Gear 2.

## December 31 · 16:12 Pacific checkpoint

**The workstation CPU is comparing four speech representations. Both Spark lanes have released with no eligible work.** [15 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (37.5%). TP286, TP288 and TP289 remain withheld. The five primary comparisons are still open as a family.

**[The stranger control passed](r48/R49-TP287-swap-cal.md).** Replacing a speaker’s acoustic features with those of an unrelated speaker produced **0 false positives in 200 trials**, below the limit of ten. Each trial used 2,000 paired resamples of 27 independent conversation components. The median absolute difference in duration, summarized across trials, was 0.492 seconds. This clears a check on the method. Whether the original voice improves prediction of the partner starting to speak within a second is still open.

The [receipt](r49/dec30a/results/TP287-swap-cal.json) covers 12,444 of 17,689 segments. We excluded 745 without an observable outcome, 3,455 with speech already underway, 1,042 too short and three lost to the [timing margin](r49/dec30a/CLOCK.md). The margin shortened 55 retained segments. All 23,197 files matched the extraction record. The worker exited at 16:03 Pacific. Both releases, all 260 frozen files and all 200 donor assignments were verified before filing.

**[The offline audit](r49/dec30a/SCRUB.md)** began at 16:13 Pacific on one Gear 1 CPU thread. The worker reached CREMA-D after preparing TESS. It will compare the original features, two degrees of word and vowel removal and changes within a clip. The formant comparison follows using the same saved predictions. [Independent replay checks](../../scripts/r49_audit_replay.py) cover the paired intervals for actors, words and conversation components. All 27 targeted tests passed. Real comparisons await the released forecasts.

Allow roughly 7–20 minutes from launch based on the earlier 11-minute verification and control run, with uncertainty from the new fits. The next single check is scheduled for 16:22 Pacific. The 16:12 check arrived. Later speech tests determine the full finish. The workstation GPU stays reserved and Spark remains in Gear 2.

## December 31 · 15:51 Pacific checkpoint

**The workstation CPU finished extraction and started verifying the files. Both Spark lanes have released with no eligible work.** [14 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (35%). TP286, TP288 and TP289 remain withheld. The five primary comparisons still await the speech work.

**[Speech extraction](r48/R49-TP287-extract.md)** finished at 15:50 Pacific after 31 hours and 52 minutes. The process exited, both leases released and all 235 frozen files matched. The eight source indexes cover **23,197 recordings and 2,382,706 complete quarter seconds**, including 2,070,861 from Seamless. The recording counts, model, operator and index hashes matched the [receipt](r49/dec30a/results/TP287-extract.json). Four unavailable acoustic fields are stored as zeros. The offline measurements share up to eight seconds of context, so they cannot establish live performance.

**[The next control](r49/dec30a/PARTNER.md)** asks how often an unrelated voice appears to improve prediction of a partner starting to speak. The new Gear 1 worker started at 15:52 with one below-normal CPU thread. It checked the first 1,100 files in 13.5 seconds. File count alone understates the remaining work because most of the audio is in longer recordings. At the initial rate per 125 ms interval, file verification would take about 30 minutes. Allow roughly 20–35 minutes from launch. The 200 comparisons follow only if all files match. More than ten false positives would rule out the partner comparison. The separate studio analyses can proceed either way.

The workstation GPU remains reserved. Spark stays in Gear 2. The 15:51 check arrived. One check is scheduled for 16:12 Pacific. The full finish time depends on the speech controls and further comparisons.

## December 31 · 15:45 Pacific checkpoint

**The workstation CPU is on the last speech source. Both Spark lanes have released and have no eligible work.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (32.5%). TP286, TP288 and TP289 remain withheld. The workstation is in Gear 1 with the GPU reserved. Spark remains in Gear 2.

The same worker held both leases and the frozen files matched. It had saved **22,480 of 23,197 recordings (96.91%)**. The Seamless index covers all 1,652 sides and 2,070,861 complete quarter seconds. TESS reached 2,083 of 2,800 clips. Subtracting the seven completed source times gives about 857 seconds for those clips, including setup. At that pace the last 717 would take about five minutes. Verification and the later speech controls still determine the finish.

The [file check](../../scripts/r49_waveproof.py) now compares the entire bank against the filed extraction totals, source hashes, model and operator before any partner scoring. Twelve constructed checks passed. The extraction receipt and real stranger controls remain pending. The scheduled 15:45 check arrived. The next single check is scheduled for 15:51 Pacific.

## December 31 · 14:00 Pacific checkpoint

**The workstation CPU continues extracting speech. Neither Spark lane has eligible work. The workstation GPU stays reserved.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (32.5%). TP286, TP288 and TP289 remain withheld. The five primary comparisons remain open as a family.

At 14:01 the same worker and both leases matched. It had saved **20,290 of 23,197 recordings (87.47%)**, up 440 since the previous check. The 1,545 completed Seamless sides contain 1,946,402 full quarter seconds. The worker had processed 93.43 GB in 25.11 hours. The last 107 sides contain 5.97 GB, about 1.61 hours at the cumulative rate or 1.71 at the recent rate. The 2,800 TESS clips follow. At the observed CREMA-D and RAVDESS speech rates they would take another 28–39 minutes. Allow **2–2½ hours for extraction** from the observation. Full verification, stranger controls and subsequent speech checks still determine the finish.

**A future sample could change an earlier measurement.** All 481 first-person sides used 48 kHz audio. In a constructed example, a pulse just after one second affected the last part of the first second when converted to 16 kHz. Before any partner scoring, the [forecast clock](r49/dec30a/CLOCK.md) now allows a 1 ms margin. The label clock, 200 donor seeds and false-call limit stay fixed. The upcoming report will count segments shortened or excluded. No stored recording was changed or extracted again.

The [support replay](../../scripts/r49_evidence.py) checks the recorded directions and held estimates without refitting. The [stream verifier](r49/dec30a/STREAM_CHECK.md) caught future-dependent prompts, dropped frames and an unresponsive voice in constructed tests. All 45 targeted checks passed, and seven reporting cases rendered in memory. Neither the learned control banks nor real-time inference have run. These checks provide no human result or display qualification.

The 14:00 check arrived. A single check is scheduled for 15:45 Pacific ahead of the expected handoff. Its delivery remains pending.

## December 31 · 08:05 Pacific checkpoint

**The workstation CPU is extracting speech. Spark has no eligible job on either lane. The workstation GPU stays reserved.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have filed evidence (32.5%). TP286, TP288 and TP289 remain withheld. The five-test correction is open.

The workstation saved **19,850 of 23,197 recordings (85.57%)**, another 330 since the previous check. The 1,105 of 1,652 completed Seamless sides contain 1,512,263 full quarter-second intervals. Both leases and the frozen scripts matched the recorded owner. Full verification of the individual files awaits the worker's exit.

Processing 72.59 GB of Seamless audio took 19.14 hours. The remaining 26.81 GB should take 7.07 hours at the cumulative rate or 7.00 hours at the recent rate. Allow **7–9 hours for extraction** including 2,800 TESS clips. Verification, the [stranger controls](r49/dec30a/PARTNER.md) and subsequent speech tests determine the packet finish.

The [offline audit](r49/dec30a/SCRUB.md) used the same receipt field for studio and TESS forecasts. The transfer hash would have replaced the studio hash and blocked the formant comparison. The two hashes now have distinct fields, checked against their respective files before any real fit. No measurements changed.

The [conditional text phase](r49/dec30a/PROJECTION.md) checks whether transcripts predict held speakers’ acoustic coordinates better than the training mean. It keeps partner response timing out of the training sample definition. The local encoder's 12 files matched the recorded intake. All 50 constructed checks passed, including the two target types, component separation, independent forecast hashes and replay without refitting. The full learned calibration, the unselected speech comparison and text training remain unrun. A valid result on spontaneous speech must determine the route before the text phase can start.

The 08:05 check arrived. One check is scheduled for 14:00 Pacific on December 31. Its purpose is to refine the estimate before the handoff to file verification. Delivery is pending.

## December 31 · 02:10 Pacific checkpoint

**The workstation CPU is extracting speech. Spark has no eligible job on either lane. The workstation GPU stays reserved.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have evidence (32.5%). TP286, TP288 and TP289 remain withheld. The five primary comparisons are still open as a family.

The workstation saved **19,520 of 23,197 recordings (84.15%)**, up 370 since the previous checkpoint. It reached 775 of 1,652 Seamless sides and 1,044,080 complete quarter seconds in that source. The recorded process still held both leases and its frozen files matched. This progress count precedes the full array check.

Of the 99.4 GB of Seamless audio, 50.1 GB took 13.3 hours. The remaining 49.3 GB would take 13.1 hours at the cumulative rate or 11.8 hours at the recent rate. Allow **13–16 hours for the rest of extraction** including 2,800 TESS clips. The verification time and conditional speech comparisons keep the packet finish uncertain.

The [held-speech test](r49/dec30a/TEMPORAL.md) now checks the saved [direction search](r49/dec30a/DISCOVERY.md), draws complete intervals before inspecting acoustics and replays every held prediction. The same speakers receive the same resampling weights across the two script halves. Only a verified result on spontaneous speech can open a projection. A calibration failure or an inconclusive finding leaves both routes closed.

All 24 constructed checks passed, including a five-fold cache replay with no refit. The 200 null and 200 planted searches, the actual speech comparison, distillation and causal latency test remain unrun. Next come the full file check, [stranger controls](r49/dec30a/PARTNER.md) and [offline audit](r49/dec30a/SCRUB.md), each after the preceding worker releases its slot.

The 02:10 and 08:05 Pacific checks both arrived on December 31.

## 20:15 Pacific checkpoint

**Workstation CPU extraction continues. Both Spark lanes are free, with no eligible job. The workstation GPU stays reserved.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have evidence (32.5%). Three primary tests remain withheld. No scientific gate was rerun.

The verified workstation process has saved 19,150 of 23,197 recordings (82.6%). It completed another 330 recordings of conversation sides since the prior check. The 405 Seamless recordings now account for 25.8 of 99.4 GB and 537,656 quarter-second intervals. Cumulative and recent byte rates suggest 21.2 and 20.6 hours for the remainder of Seamless. Allow roughly **21–24 hours of extraction** including TESS, followed by verification and conditional studies. The full packet has no reliable finish time yet.

The [learned direction control](r49/dec30a/DISCOVERY.md) now has 24 estimators at five candidate sizes, two continuous comparison models and a sampler that chooses complete ticks before inspecting the signal. A constructed check exposed two pairs of identical direction sets. Changing the starting radius and the determinant calculation distinguished all 24 sets on that fixture. Twelve mechanical checks passed. The 200 paired calibration worlds and the real-speech test remain unrun. Neither speech-to-text training nor live display qualification has started.

The 20:15 checkpoint arrived. The December 31 check scheduled for 02:10 Pacific subsequently arrived.

## 14:20 Pacific checkpoint

**The workstation CPU is running. Spark has no eligible job following the failed controls. The workstation GPU stays reserved.** [13 of 40 units](r49/dec30a/ROW_STATUS.md) have evidence (32.5%). No new primary result has landed.

The 14:22 native check matched the worker, frozen files, both CPU leases and GPU reservation. Progress reached **18,820 of 23,197 recordings (81.1%)**. The first six sources account for 18,745 clips and 290,225 complete quarter-second intervals. Just 75 Seamless files added 86,448 intervals. The earlier six-hour extrapolation from short recordings was too low. At the observed Seamless rate and the remaining file sizes, **roughly 30–35 hours of extraction remain**, including the final TESS set. Full verification, partner controls and subsequent fits come afterward. Their timing remains uncertain.

The archive confirmed that EmoGator, AMI and MOSEI have no additional eligible aligned waveforms for this run. The [source and measurement notes](r49/dec30a/SCRUB.md) record the limits. CREMA-D's tabulated votes have no channel field. The audit uses explicit voice-only responses and keeps training speakers and scripts separate from the joint test. Thirteen constructed checks passed for the [stranger control](r49/dec30a/PARTNER.md) and the offline audit. No listener comparison, speech-to-text fit or live display has qualified.

The 14:20 check arrived and scheduled the 20:15 check.

## 08:40 Pacific checkpoint

**The workstation CPU continues speech extraction. Spark released the GPU at 08:41 and CPU at 08:42.** The failed controls left no eligible Spark generation work. Workstation GPU reservation unchanged.

**[13 of 40 units](r49/dec30a/ROW_STATUS.md) have evidence (32.5%).** Three primary and two companion reports record unavailable effects separately. [Holm](r49/dec30a/HOLM.json) still has five places. No held test acquires a measured p-value.

| Control | Observation | Decision |
| --- | --- | --- |
| [Writer](r48/R49-TP286-cal.md) | Plain capped 4 of 30 drafts (13.3%). The other six routes capped none. The pooled 4/210 would conceal the per-route miss. | [Withhold TP286](r48/R49-TP286-test.md). G89 met dominance (55/60) and identity (30/30), but the writer missed its 3% limit and the mini-model independently failed. [Length comparison unavailable](r48/R49-TP286-ext-length.md). |
| [Clarification](r48/R49-TP288-clarify-cal.md) | 9/40 exact matches against 34 required. Four disclosure errors, one invalid simulation and 4/20 unnecessary interruptions. | [Withhold TP288](r48/R49-TP288-test.md). The independent voting arm had already failed. [No final-use evidence](r48/R49-TP288-ext-disclosure.md). |
| [Pushback](r48/R49-TP289-cal.md) | 9/40 stable wins, 31/40 unstable. In 29 pairs, reversing the options changed which reply won because the judge chose the second slot both times. Two pairs had just one tie. | [Withhold TP289](r48/R49-TP289-test.md). The same three pressure messages were supplied for both alternatives. No inference about user behavior follows. |

The [read-only audit](r49/dec30a/PILOT_DISPOSITIONS.md) compared 670 saved pilot and clarification calls against their ordered file hashes. No natural-task generation, training or new judging was added by that audit. The [pilot costs](r48/R49-TP286-test.md) total 190.42 request seconds for plain answers, 134.70 for Stance A and 506.55 for the three combined hybrid drafts on the same 30 prompts. Hybrid selection and grading are excluded. The separate pre-training check used different tasks.

At the signed workstation check, 2,580 of 23,197 recordings had completed. At that rate the remaining extraction alone would take roughly six hours, with considerable variation possible across archives. The [partner control](r49/dec30a/PARTNER.md) now verifies each saved file before drawing the 200 stranger matches. Four constructed checks cover timing, tail exclusion, fold isolation and repeatability. No speech support claim, distillation or HUD qualification follows yet. The pinned EmoGator projection excludes waveforms. AMI has 288 of 682 channels pending clearance and MOSEI lacks qualified audio. The archive thread was asked about already approved local holdings.

The 08:40 checkpoint arrived and scheduled the 14:20 check.

## Earlier block

**At 08:15 Pacific, the workstation CPU and Spark GPU were active.** Spark CPU released at 08:15 after the last ready input checks. The room analysis cannot start, and further scoring depends on the GPU or speech outputs. The workstation GPU remains reserved.

**10 of 40 registered units filed (25%).** This is progress through the [unit table](r49/dec30a/ROW_STATUS.md), including failed controls. None of the five primary comparisons has a measured verdict. The [five-member correction](r49/dec30a/HOLM.json) remains open. Several days of work remain possible. The missing SYCON roster and incomplete speech inventory make the final date uncertain.

## What closed or remains unavailable

* **Preference training is held.** The [CUDA test](r48/R49-TP286-stanceb-stage0.md) of the pinned 1.5B instruction model produced 18 missing stops in 200 generations (9%) and no blank replies. Three misses were admissible. All 25 saved batches and 53,934 generated tokens were checked against the stop IDs. [No adapter fork or G1B search](r48/R49-TP286-stanceb-hold.md) is eligible. Frozen 9B replies can still be compared on their own.
* **Real voting rooms are held.** The [choice mixture](r48/R49-TP288-mixture-cal.md) split 46 of 200 single-population controls and 210 of 1,000, exceeding limits of six and 35. The larger bank includes the first 200. Recovery of 200/200 and 999/1,000 planted minorities does not remedy the false positives. The separate clarification arm remains open to calibration.
* **The Cheng requirement cannot be met from these files.** [Study 3](r48/R49-TP290-ext-scenario.md) has four scenario numbers in 800 rows, with groups of 198–205. The earlier wording join collapsed them into one. Correct grouping does not supply 50 independent scenarios. Study 2 also has four. A seven-benchmark TP290 verdict remains unavailable.
* **Q111 lacks 240 SYCON openings.** The archive thread has the request. The remaining 360 prompts are frozen separately. No substitute debates were introduced. The [workstation intake](r48/R49-TP287-bind.md) also found partial AMI coverage and no raw MOSEI audio. Coverage of the full speech and diary comparisons remains unresolved.

## Active independent work

| Check | Observed | Interpretation |
| --- | --- | --- |
| Q109 | 112 of 210 pilot drafts at the latest signed check. Seven physical routes, 30 excluded prompts, 512 new tokens per call. | G89 must still compare 60 dominance and 30 identity pairs in both orders. The same block then tests 40 pushback fixtures independently. |
| TP286 verifier component | In 200 constructed time-allocation disputes, the old rule chose 200 echoes and the new rule chose all 200 bridges. | Template recovery only. The complete calibration also requires truncation and mirror checks. |
| [Speech recovery](r48/R49-TP287-cal.md) | 198/200 planted and 0/400 null calls. | Coordinate scaling without isotropic whitening cleared the constructed check. |
| [Support check](r48/R49-TP287-supportgate-cal.md) | 200/200 planted and 0/200 continuous false calls. Each panel used 576 unselected ticks and 25 reference clouds. | Known synthetic axes. Real speech requires learned axes, both smooth rivals and stranger controls. |
| Workstation extraction | 1,080/23,197 recordings at 08:15. | Complete 250 ms acoustic ticks and weighted 125 ms feature bins. The eight-second offline context cannot establish causal latency. |

The [Spark rosters](r49/dec30a/ROSTERS.md) contain 1,720 distinct normalized openings across Q109 (800), Q110 (500), the Q111 subset (360) and 60 disclosure controls. Q109 has 585 clusters and five 160-opening folds. Q110 has 420 clusters and five 100-opening folds. The input audit preserved all 1,050 Lost shards in Q110 and 116 in the control set. Six evaluation inputs and one control exceed 8,192 tokens under the pinned tokenizer. The [disclosure protocol](r49/dec30a/DISCLOSURE.md) enlarges input context without changing the 512-token output allowance. The [entailment classifier](r49/dec30a/ENTAILMENT.md) passed three direction checks. Its eight features cannot stand in for welfare judgments.

Next, verify the active workers by their native identities. On GPU release, check the saved call chains, file the [pilot](r49/dec30a/PILOT.md) and run the independent 60-case disclosure control. Admit only qualified comparisons. Require unselected-tick support assessment before speech-to-text training, and independent causal prefix and p95 checks before any live qualification. No model, display or endpoint has been promoted.

## Record

The [preflight](r49/dec30a/GPT_PREFLIGHT_REVIEW.md) and [registration](r49/dec30a/REGISTRATION.md) preceded scoring. Ten terminal worker blocks have verified exits and releases. Control tests exercised 32 combinations of branch decisions, 510 mocked pilot calls, 60 mock disclosure cases and 1,600 mirrored orders. These are implementation checks. The first speech support report draft mistakenly said six false calls were allowed. The registered preflight and frozen code both specify ten. Only that sentence changed. The observed count remains zero.

Results and conditional holds appear in the [digest](HELD_RESULTS_DIGEST.md) and [inventory](HELD_RESULTS_INVENTORY.md). No study participant rows or private model artifacts are included.
