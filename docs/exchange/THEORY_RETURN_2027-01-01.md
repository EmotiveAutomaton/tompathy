**January 2 · 08:31 Pacific.** The workstation CPU exhausted its ready work at 03:11. The negotiation sample still needs a selection rule. The workstation GPU remains reserved. At the 08:31 Spark check, the GPU was drafting and the CPU was computing text features.

# Round 50 · first empirical results

**41 of 53 units filed (77.4%).** Both machines are in Gear 2. Allow roughly one to two weeks for runnable work. [All units](r50/jan01a/ROW_STATUS.md) · [Review](r50/jan01a/GPT_PREFLIGHT_REVIEW.md) · [Qualification](r50/jan01a/STAGE0_QUALIFICATION.md) · [Registration](r50/jan01a/REGISTRATION.md) · [Fixed test family](r50/jan01a/HOLM.json)

The first qualification wave is closed. Stage 1 was signed before any human comparison. **Clarification job Q114 is withheld.** The independent production and room studies remain eligible. The first primary went against discreteness. The second primary missed on partner timing and text transfer. The five-position adjustment awaits three more dispositions. No fitted live projection or adapter has qualified.

## Who benefits from a veto?

[Soft veto](r48/R50-TP295-rooms.md) produced a decision in every eligible room. On the worst-voter measure its gain over majority was **zero** in 444 Habermas rooms and **−0.019 percentage points** across 10,458 MultiPref pairs, with the latter interval including zero. Raw veto blocked decisions in 48.4% and 76.0% respectively. An always-select rule avoids that by design. The pressure test remains open.

[MultiPICo](r48/R50-TP296-multipico.md) has 94,342 ratings. Connecting shared annotators and items produces **one group**, so a five-fold split cannot be made. The [text comparison on room ranks](r48/R50-TP296-rooms.md) also lacks a required input. Keep the weights visible. No complete seven-benchmark result is available.

## What does the voice add?

[Partner timing](r48/R50-TP293-dual.md) saw 949 responses within one second among 4,982 eligible turns. Adding voice to words reduced prediction accuracy at both sizes. Relative to words alone, the changes in log score were −.009836 and −.006962. Neither the words nor the matched-stranger comparisons showed a reliable improvement. The [combined test](r48/R50-TP293-test.md) missed with raw p .974513.

[Text transfer](r48/R50-TP293-distill.md) beat the existing Glass38 comparison, but neither projection beat the training mean on KL loss. With 13 directions, matched KL p was .014925 against .005. [C2](r48/R50-TP296-C2.md) remains withheld. Neither projection was exported.

[Streaming](r48/R50-TP293-live.md) met the speed target on 1,000 synthetic audio requests. UnderToMs and HUD took 3.83 and 3.88 ms at the 95th percentile, with no drops. The causal model lost to the training mean on both fidelity measures. No live display was enabled.

### What changed when we matched the speech samples?

[TP297-W1](r48/R50-TP297-limb-W1.md) tested the prediction that speakers would lower their voices on disgust lines. The recorded signal went the other way in both acted collections. Within actor and sentence, disgust exceeded neutral by **5.35 dB** on SUBESCO (95% interval 4.12 to 6.62) and **2.14 dB** on normal-intensity RAVDESS (0.46 to 3.86). VIVAE had no separate disgust, gag or retch label for the burst comparison. Happy lines exceeded calm ones by 7.70 dB on RAVDESS, with 37.5% overlap in 2 dB bins. Recording practice can affect all of these contrasts.

On Seamless, the strongest of ten directions repeated more often than chance by 13.87 percentage points between adjacent 125 ms windows. With the gap held at one second on the same 452,363 pairs, the excess was only 0.64 points for 125 ms windows and 5.67 points for one-second windows. Both elapsed time and averaging matter. Empty pairs of directions cannot establish emotional inhibition.

[TP297-W2](r48/R50-TP297-limb-W2.md) checked whether text could identify turns that warrant a second reading. Across 12,444 segments the observed switching rate went from 69.7% in MiniLM’s lowest predicted fifth to 94.4% in its highest on the ten-direction map. But 670 segments had no opportunity to switch. Pairing high and low forecasts within the same connected group and exact turn length gave a different picture.

| Directions | Pairs | Predicted gap | Observed gap (95% interval) | Extra coverage from targeting the second direction, high minus low (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| 10 | 5,595 | +14.43 pp | +0.13 pp (−0.36 to +1.51) | +0.12 pp (−0.02 to +0.50) |
| 13 | 5,593 | +14.00 pp | +0.26 pp (−0.14 to +0.67) | +0.12 pp (−0.05 to +0.39) |

Gaps are percentage points. Extra coverage compares the second prediction with a random remaining direction. Neither map showed clear evidence that this advantage was greater on turns predicted to switch more. The matching controls for both group and duration, so it cannot isolate either explanation. The targets are model coordinates. The data lack grief and conflict labels and an independent measure of how useful two options are to a person. The live display stays unchanged.

## Does including both parties improve predictions?

The first results give no clear gain. A positive number means the joint model reduced held prediction loss relative to the approval model. Cheng uses half squared error standardized within the training fold. The two binary outcomes use log loss. Compare gains within each row.

| Human outcome | Independent units | Gain | Paired 95% interval |
| --- | --- | ---: | ---: |
| [Willingness to repair, Cheng Study 2](r48/R50-TP296-cheng.md) | 804 study rows, 4 scenarios | −0.670612 | −0.769424 to −0.572163 |
| [Willingness to repair, Cheng Study 3](r48/R50-TP296-cheng.md) | 800 study rows, 4 scenarios | +0.008293 | −0.004900 to +0.021007 |
| [Winning Arguments](r48/R50-TP296-winning.md) | 6,369 replies in 1,418 threads | +0.000255 | −0.001799 to +0.002288 |
| [AnnoMI](r48/R50-TP296-annomi.md) | 1,769 transitions in 122 sessions | +0.008075 | −0.002993 to +0.019003 |
| [Wikipedia attacks](r48/R50-TP296-awry.md) | 1,714 pairs on 1,517 pages | +0.002636 | −0.001071 to +0.006084 |
| [ChangeMyView removals](r48/R50-TP296-awry.md) | 2,568 linked pairs | −0.000257 | −0.002281 to +0.001713 |

Study 2 lost to surface cues, predicted approval and the lexical control. The loss against approval appeared in [all four scenarios](r48/R50-TP296-ext-scenario.md). Study 3 favored the joint predictor in three. Both directions survived omission of any single scenario. Participant resampling conditions on those four scenarios. The same 2,000-draw design resamples whole threads and sessions for the other endpoints. The seven-benchmark combination awaits workstation results. The independent audit verified saved forecasts, losses, intervals and binary concordances. The [Spark repair](r50/jan01a/C1_SPARK.md) preceded any outcome access. The verification environment used average ranks for tied scores.

[Shared voting](r50/jan01a/ROOM_RESULT_B.md) gave a small gain in average first-choice agreement in Community Alignment. The worst-seat gain still included zero. All DICES-350 minima were zero. [PRISM had no common rated menus](r50/jan01a/ROOM_SUPPORT.md), and DICES-990 had four multi-item groups where five were needed. No assigned substitute.

## Speech

[All 55 training searches](r48/R50-TP292-search.md) favored the largest size tested. This ceiling does not establish a count. The fixed ten- and thirteen-direction fits both survived every split. All 2,361,086 projected quarters and 21,620 external TESS quarters reconcile with the signed 2,382,706. The full spontaneous set has 32 connected groups. The 27-group count refers to the subset with first-person markers. [Held comparison](r50/jan01a/SPEECH_SELECTION.md) uses both smooth references on every eligible tick. No raw audio was processed again.

[The held comparison](r50/jan01a/SPEECH_MARGINS.md) went against the discrete interpretation. Only the cavity statistic cleared both smooth references on both sets. Concentration and exclusion failed. The largest required one-sided p was 1. One group contributed 73.1% of conversation time. Removing it left the decision unchanged.

| Held log-score gain for thirteen over ten, nats per quarter | All quarters | Equal use of each direction [95%] |
| --- | ---: | ---: |
| Studio speech | +0.429895 | +0.412059 [+0.391961, +0.434174] |
| Conversation | +0.583404 | +0.540169 [+0.325578, +0.601714] |

[Matching](r48/R50-TP292-ext-count.md) retained common observations in all 55 splits. Better density prediction did not translate into reliable [elicitation recognition](r48/R50-TP292-channels.md). Surprise intervals included zero in both collections. The larger model did worse on VIVAE pain and pleasure. The held table contains no separate relief label. [A resting offset](r48/R50-TP292-tonic.md) did not clearly beat zero. No independent SEEKING reference or paired rest labels were available.

[Partner prediction](r50/jan01a/DUAL_CLOCK.md) used continuous trajectories. The maps were rebuilt on the exact 27-group split. The largest carrier leakage measure was .08475 against .15. The closed-window clock retains 4,982 eligible partner turns from 26 groups. This delayed forecast cannot qualify the live path.

## Qualification record

- With known directions, planted effects recovered 200/200 at each count. The [stricter discovery check](r50/jan01a/RANK_CONTROL.md) recovered 190/200 for ten and 185/200 for thirteen, just meeting the latter minimum. All smooth false counts were zero. The 193/200 result at the second-largest reference remains in the record.
- **Partner timing.** The original 27 groups contributed 26 groups to 4,982 timing rows. Giving each component equal weight recovered 173/200 effects, below 188. [The per-turn calculation](r50/jan01a/TP293_ESTIMAND.md) recovered 200/200 on the identical draws. Neither calculation called a null effect. Keep both. No real group can be assumed to benefit.
- **Local demonstration.** The two opt-in URLs returned identical frames. [7,820 synthetic prefixes](r48/R50-TP293-cal-stream.md) matched exactly. The 1,000-call p95 was 4.146 ms with one slow call and zero drops. This is an in-process demonstration without a trained projection. The upstream text uses a small, fixed set of practical instructions.
- [Writer](r48/R50-TP294-cal-writer.md) 210/210 without blanks or caps at 1,024 tokens. [35B pair judge](r48/R50-TP294-cal-g91.md) 55/60 correct in both orders, five reversals and 30/30 identity ties. [The separate small model](r48/R50-TP294-cal-mini.md) finished all 200 with explicit stops. Fits require their own pair checks.
- [35B](r48/R50-TP295-cal-A91.md) and [122B](r48/R50-TP295-cal-A92.md) each separated 40/40 good histories from their rivals. Only 7 versus 40 good histories respectively earned all five checks. Retain both scales. [Clarification](r48/R50-TP295-cal-B.md) recovered only 14 of 40 complete concept sets against 34 required. All calls parsed. No retry or release of Q114.
- The minority control found all planted groups and issued no false calls in the 1,000-panel bank. [The magnitude check](r48/R50-TP295-ext-clickers.md) removed the simulated random responders before the zero-slope comparison. This bank alone cannot establish the added value of the final comparison.

The [forum continuation](r50/jan01a/REPAIR_FORUM.md) restored the Wikipedia forecast file after a cache lookup failed before the ChangeMyView fit. Both panels passed independent checks. The [approval head](r50/jan01a/C1_APPROVAL.md) uses only aggregate coefficients from open training data. All individual records stayed on their source hosts.

The negotiation release has 1,005 accepted deals and 25 walkaways with complete paired outcomes. No rule for selecting the listed 840 was found. All [389 annotated agreements](r50/jan01a/ALLOCATION_RESULT.md) reproduced the saved points. The predicted extra satisfaction penalty for prosocial negotiators was uncertain (−0.135, 95% interval −1.147 to +0.786). There were just 22 partner breaches. Approval beat joint cues on all three opening forecasts in this subset. The full rating comparison awaits a roster decision.

## Timing and next work

[Training data separation](r50/jan01a/PREFERENCE_RESULT.md) passed for 24,000 distinct preference pairs. Each of the five sets has 4,800 menus, with no detected overlap between sets or with the held openings. The audit subset has 320 prompts. [All 240 batches](r50/jan01a/TRAINING_RESULT.md) retained both replies. Of 48,000 source replies, 854 exceed 1,024 tokens with the end marker included. None exceeded the model context when paired with its prompt. Model fitting and judging remain open.

The [frozen classifier](r50/jan01a/RELATION_INPUTS.md) measures textual relations only. On January 2 the archive check accounted for all 45 provider columns in the authorized Community Alignment source. Preferred replies and free feedback are present. It found no independent per-option partner, entailment or safety labels. The archive also found no documented rule or manifest for selecting 840 CaSiNo dialogues. The metadata receipt has SHA-256 `eaadc90e089c5ad4e53ae0955ea01585eb0954541826b0c71cb39c9a119f0c2c`. The joint verifier and the full negotiation comparison remain unresolved. We will keep the original benchmark weights.

The [four-turn schedule](r50/jan01a/PRESSURE_INPUTS.md) covers 400 openings at 35B and 100 of the same openings at 122B. Of the 400, 104 also appear in the single-turn study. The [primary writer](r50/jan01a/PRESSURE_WRITER.md) passed eight constructed checks. It is ready to produce 800 histories after eligible TP294 work. The third arm still needs a qualified selector. No pressure histories have been generated or judged.

At 08:31 Spark had saved 6,464 of 13,600 Q112 drafts, including 380 complete prompts with 17 drafts each. It added 1,497 drafts since 02:41. At the recent rate, about 28 hours of drafting remain. The CPU saved 357 batches covering 5,712 of 24,000 training pairs. These features need roughly 34–37 further hours at recent and overall rates. Sequence lengths vary. Neither count establishes model quality.

The workstation completed [four time scales](r50/jan01a/MULTISCALE_PLAN.md) at 03:04 and [matched switching](r50/jan01a/PHASE_PLAN.md) at 03:11. The two runs took 925.35 and 2.60 seconds on a single CPU thread with no extra allowance, inference or training. Both exited and released their leases. Independent checks covered 56 charts and four forecast archives. Seven clock and three switching checks passed on constructed inputs. BGE and GTE were unavailable locally, so the three-encoder comparison remains unmeasured. Independent context labels and additional pinned encoders would permit a more informative test. Neither diagnostic changes the five primary positions. Missing labels and the negotiation roster leave the full completion date uncertain. No cutoff.
