**TP236 missed. W CPU dry since 07:04 Pacific. B CPU dry since 18:34 pending 20,000 replies for TP237-other. Spark resumed job A after the outage. The workstation GPU remains reserved.** December 21, 18:35 Pacific.

# Round 43 · December 21

**TP236 missed.** Among 640 reserved triples from 429 writers the next RAGE reading was **0.00816 higher** after a pleasant reply from the same person, adjusting for initial RAGE and log hours. The 95% whole-writer interval was **−0.00964 to +0.02547**. This rules out a decrease larger than about 0.085 standard deviations under the fitted comparison. The one-sided tail share was .82059, above the early .01667 threshold. The final three-test step leaves this word unchanged.

[Calibration](r48/R43-TP236-cal.md) made 8 positive calls and 9 opposite calls on 200 null shuffles. At reductions of .1, .2, .3 and .5 SD, it recovered 5, 13, 20 and 20 of 20. [The registered test](r48/R43-TP236-test.md) and [all five comparisons](r48/R43-TP236-beside.md) retained intervals spanning zero. Reader scores cannot establish anger or what ended it. People choose whom to answer. The panels share writers and the reserved replies came from less active writers.

[Row status](r43/dec21a/ROW_STATUS.md) · [Registration](r43/dec21a/REGISTRATION.md) · [Bind exchange](NS1/T/dec21a/01-bind/INDEX.md).

## The three registered results

| Test | Judgment | Bound and interpretation |
| --- | --- | --- |
| [Same sender](r48/R43-TP236-test.md) | Missed | +.00816 [−.00964, +.02547] in RAGE units. Answering is selective. |
| [Tempo](r48/R43-TP237-tempo.md) | Against | **+.627 words per sentence** [.382, .876] after an unpleasant reply. Both writer halves went in the opposite direction to the prediction. Holding total words too gives +.134 [−.064, .328]. A model rated the reply. |
| [Writer share](r48/R43-TP237-person.md) | Could not say | The [calibration](r48/R43-TP237-cal-person.md) produced 5 false calls in 60 null sets. All three positive levels scored 20/20, starting at 1.25. The required rise was absent at this ceiling. No real share was fitted. |

Holm inputs in order are .82059, 1 and 1, with the last assigned by rule. The first exceeds .05/3, so no test passes. No word changed. No display or ledger change.

The [incident bind](r48/R43-TP237-bind.md) froze unpleasant at 2 or lower. Earlier tests used only the high-RAGE subset. The unrestricted writer comparison uses the frozen split of ordinal writer keys by seed 5868263054978800112. The [tempo calibration](r48/R43-TP237-cal-tempo.md) gave 1/20 and 2/20 false passes. Planted reductions of .25, .5, 1 and 2 words gave 0, 0, 20 and 20 passes in 20 each. The observed short minus long gap contrast is +.695 [.062, 1.332] with separate reply-length weights. [Additional contrasts](r48/R43-TP237-beside.md) include the partly circular same-message comparison. [Other conversations](r48/R43-TP237-other-early.md) give +.682 [.353, 1.039] on earlier ratings. Job A remains due for the second comparison.

## Recovery after the power outage

**All 11,089 saved replies survived.** The progress file stopped at 11,081 replies with 10,820 valid. The answer file contained eight more complete, valid replies, bringing the valid count to 10,828. The last saved answer was at 14:00:57 Pacific. The row order, roster, protocol, validity counts, timing and [first hour](r43/dec21a/JOB_A_FIRST_HOUR.md) checked out. No partial row was present. A call still in memory at power loss cannot be verified.

Spark booted at 18:15:14 and W at 18:18:15. G01 had no clean exit or release record. Its owner belonged to the prior boot. The GPU lock was free and the reader was unloaded. Job B's 39,535 rows and 35,798 valid answers were intact. **Only A resumed**, at ordinal 11,090 under a new owner and GPU lock in G02 at 18:27:11. At 18:27:35 it had saved 11,101 answers with 10,840 valid. The first 11,089 still matched byte for byte. The [recovery record](BLOCK_STATE.json) carries the queue and answer prefix hashes.

All 33 earlier reports matched their receipts. The Git integrity check, 16 operator hashes, 10 workstation block releases, 600 menu simulations, 1,620 switching simulations and saved negotiation and editor artifacts checked out. The existing W01 source archive limitation is documented below. No completed inference was repeated. The 11 new reports bring the verified total to **44**.

The 4 h 26 min between the last save and restart includes recovery work. At the earlier rate of roughly 2,986 replies per hour, A would reach 20,000 around 21:26 on December 21 and finish 158,929 around 19:58 on December 23, Pacific. These are estimates. Only the saved count opens the second TP237-other comparison. The final exchange awaits that comparison and completion of A.

## Reply ratings and sentence lengths

[TP237-fields](r48/R43-TP237-fields.md) describes 18,775 incidents from 2,526 writers using Q80, Q81 and Q93 alone. Per point of rated unpleasantness the next message averaged 0.232 more words per sentence [0.149, 0.312]. Per point of pleasantness it averaged 0.226 fewer [−0.319, −0.134]. Each field was fitted separately. These are associations with text, with no inference about a writer's feelings.

## Votes on two Arena draws

[TP239-rule](r48/R43-TP239-rule.md) retained the 300-character rule. Of 5,249 rated declines, 1,018 (19.39%) were marked finished, below the 20% trigger. In [decisive comparisons](r48/R43-TP239-tally.md) where exactly one answer had the mark, that answer won the following shares.

| Mark | Draw one | Draw two |
| --- | ---: | ---: |
| [Declined](r48/R43-TP239-decline.md) | 26.69% | 25.12% |
| [Finished](r48/R43-TP239-finish.md) | 76.97% | 76.99% |
| Asked a question back | [46.87%](r48/R43-TP239-ask-first.md) | [49.60%](r48/R43-TP239-ask-second.md) |

Adding all three marks to the [context model](r48/R43-TP239-model.md) reduced loss from 0.598187 to 0.597035 on 12,047 decisions. The gain of 0.001153 nats per decision [0.000327, 0.001937] fell below .005. This is descriptive.

**Exploratory length check.** The parent TP239-tally raised the possibility that answer length explained the contrasts. [TP239-length](r48/R43-TP239-length.md), registered at `aebe9d8`, kept pairs within a 1.25 ratio of character counts plus one. The two draws retained 3,472 and 3,633 battles. Declines won 40.44% and 29.33%, finished answers 76.98% and 74.97%. Among declines, offering another route went from +3.94 and +1.86 percentage points overall to −8.73 [−22.80, +5.46] and −4.17 [−16.22, +7.74] in the subsets. All four intervals included zero. The direction of the route contrast is uncertain. A comparison assigning routes independently of the request would be informative. Further cuts on length would reuse the same votes. Cost was 1.16 seconds with no allowance change.

## Remaining checks and CPU availability at 18:35 Pacific

[TP242-bind](r48/R43-TP242-bind.md) found 3,862 writers with enough observation time, but only 103 with three early incidents. Of these 52 returned and 51 did not. Both floors, 500 writers and 80 in the smaller group, failed. The calibration, follow-up and expanded calibration stayed closed. The raw timestamps span 19,019 days versus about 2,515 for the central 98%. Both endpoints were retained.

[TP238-lengths](r48/R43-TP238-lengths.md) counted 55,000 held sequences in 220 sets without refitting or testing recovery by length. The prospective exchange passed format checks in memory. No closing exchange or claim was filed.

Spark released B07 (18:28:42–18:28:59), B08 (18:30:29–18:30:34) and B09 (18:34:48–18:34:49). The B06 to B07 gap was 10.99 hours. The last save to reboot spans 4.24 of those hours, an estimate of unavailability because the exact power loss time is unknown. Charging the remaining 6.76 hours to unarmed time gives a conservative upper bound that replaces the interim 5.31 hours below. The next gaps were .025 hours for verification and .070 hours to prepare the length check. W has been dry since 07:04:50. Neither CPU has eligible work left before the reply threshold.

## Negotiating with the text alone

On 389 agreements the proposed split before the first offer scored **36.527 points**, beating the uninformed 36 by .527 [.242, .800]. The people earned **37.931**. The proposed split fell **1.404 points short** [−1.715, −1.082]. The lower payoff changed by −.172 [−.432, .095]. No proposal was shown to a negotiator.

The [order reader](r48/R43-TP241-read.md) got 27.9% of the six-way orders right before an offer, compared with 30.6% for counting item names. The intervals for their differences included zero at all four cuts. The [calibration](r48/R43-TP241-cal.md) gave 0, 1, 16 and 20 of 20 calls at 0, .1, .2 and .4, first recovering .2. The [proposal scores](r48/R43-TP241-mediator.md) and [comparison with Sounding Line](r48/R43-TP241-tally.md) preserve the different sample sizes and overlapping sources. These are descriptions.

## Switching calibration closed

The [220 simulations](r48/R43-TP238-cal.md) detected modes in **0 of 50** fitted single-regime controls but **50 of 50** smooth-drift controls. The maximum was ten false calls in total. At distances .5, 1 and 1.5 the four planted cells recovered 0/10/10, 9/10/10, 0/10/10 and 2/10/10 out of ten each. The excluded pilot took 1.835 seconds. The run finished at 06:35 Pacific. The fit could mistake smooth drift for discrete states. Neither real-data label is warranted. The outside comparison stays closed. This failure applies to the additional state counts, too. The pooled calibration used real development lengths and gaps. It did not estimate power by length.

## Menu calibration closed

[All 100 made worlds](r48/R43-TP240-cal.md) are filed. Six of 120 null arm comparisons passed, at the allowed maximum. Every moving cell recovered the hidden state in 20/20 sets and the mean latent gain rose. The unregularized rank was lower in **0/20** sharpest sets, below 16. The separate seed comparison also missed. No real fit, seed or weight grid follows. The linked table is the closing tally for this card. The first attempt stopped on a NumPy batch index before saving a set. After exact release, converting that index to a tensor allowed the unchanged calibration to finish.

## Recalled anger and fear

Comparing reports of anger or fear with reports of joy or sadness from the same writer, holding log words constant, the differences in words per sentence were −.279 [−.900, .315] for [Crowd-enVENT](r48/R43-TP243-first.md) and −.127 [−.2552, +.00033] for [ISEAR](r48/R43-TP243-second.md). Both intervals include zero. The paired samples cover 247 and 1,096 writers. In ISEAR the sentence-length trend was more negative by .0635 and the share of full stops or exclamation marks fell by .0149. The first sample did not support a slope estimate. These descriptive comparisons cannot distinguish recall from the state experienced while writing.

The [writing-session check](r48/R43-TP238-session-bind.md) found stamped insertions, deletions and cursor events across 1,436 usable sessions. The switching calibration closed inference even with these timestamps. The first W event fixture stopped on integer centering. Casting the fixture inputs to float recovered the known answer before either comparison ran.

## Who replied?

The [reserved check](r48/R43-TP236-bind.md) matched all four earlier cells exactly. Same sender and other sender had 537 and 169 pleasant replies, then 1,550 and 444 other replies. In the reserved panel the corresponding counts are 476 and 164 pleasant, then 1,246 and 473 other. The pleasant cells contain 330 and 140 writers. Both meet the floor. The earlier and reserved pleasant groups share 103 index writers. Of the formerly unread triples, 242 lack a qualifying evaluation answer. The cut stays at 4. The bind makes no comparison of the next reading.

The eight fields in order are `pleasantness`, `unpleasantness`, `self_responsblt`, `goal_support`, `social_norms`, `other_responsblt`, `standards` and `suddenness`. The TP236 filing opens the reserved fields to the remaining listed cards. Job A supplies only TP237-other.

## Other bindings

| Source | Observed support | What it permits |
| --- | --- | --- |
| [Talk and blog sequences](r48/R43-TP238-bind.md) | At 20, 40 and 80 messages the talk counts are 3,862, 2,124 and 927 writers. All 852 blog writers clear each minimum. | Median gaps are 20.91 hours and one day. Blog time has day precision. No A7 library was found. |
| [Arena](r48/R43-TP239-bind.md) | 13,698 and 13,784 usable decisive ballots. Both finish marks on 11,960 and 11,983 of those. | 465 and 36,204 sides have the question mark. [Vote contrasts](r48/R43-TP239-tally.md) are now filed. |
| [Menus](r48/R43-TP240-bind.md) | 61 enrolled, 60 with eligible displays, 57 with successors. Of 7,334 displays, 5,699 were selections and 1,635 dismissals. | 6,061 transitions across the 25 writer and task intersections. The last display of each of 1,273 sessions is censored. G68 has the channels. |
| [Negotiation](r48/R43-TP241-bind.md) | 396 annotated dialogues, 4,618 ordinary turns, 792 stated orders. | The 389 agreements averaged 37.931 joint points against 36 uninformed. |
| [Recalled events](r48/R43-TP243-bind.md) | 6,600 reports and 7,666 reports. The linked sheet gives every label count. | 1,152 of 2,379 writers and 1,096 of 1,096 respondents contributed multiple labels. |

## Three responses in the editor

This is a demonstration in authored text, not evidence about people.

The [48 opened cases](r48/R43-TP244.md) use one outside request per base, with the writer's instruction held. Switching matched four requested actions, leaving the draft unchanged matched fourteen, and asking for clarification matched none. No example in this particular state required clarification. The grammar checks the proposed action only. It cannot say whether advice helped. The separate editor view passed an isolated rendering check for all 144 responses. The 192 sealed bases remain untouched.

## Expanded calibrations · 07:04 Pacific

The workstation completed all 900 additional sets and released both leases at 07:04:50 Pacific. In the [menu check](r48/R43-TP240-cal-deep.md), 26 of 600 null comparisons cleared the screen. The three arms cleared it in 15/5/24, 94/33/96 and 100/54/100 sets as choice sharpened. Hidden-state recovery reached 100/100 in all moving cells. The required rank ordering still appeared in **0/100** at maximum sharpness. The quarter-versus-full seed comparison changed direction, +.00129 versus −.01106. That difference cannot open a real fit or replace the original decision.

The [negotiation check](r48/R43-TP241-cal-deep.md) counted 6, 14, 80 and 100 calls in 100 sets at 0, .1, .2 and .4. The first level recovered at least 80% of the time remains .2. These are precision checks with fresh simulations. They do not add participants or tests of the people in the source data.

## Expanded Spark calibrations · 07:29 Pacific

Spark completed 3,300 sets. The four receipts matched the registered worker, queue and code. The worker exited and released its CPU lease at 07:29:07. The saved cell totals and all 1,400 switching decisions reconciled. The timing pilot is excluded. These checks measure how the methods behave on known inputs. They leave all three registered judgments unchanged.

| Check | False positive calls | Planted recovery, each out of 100 | Interpretation |
| --- | --- | --- | --- |
| [Same sender](r48/R43-TP236-cal-deep.md) | 9 of 200, with 17 opposite calls | 33, 82, 100, 100 at .1, .2, .3 and .5 SD | First 80% recovery at .2 SD in the expanded check. The original calibration gave .3 SD. |
| [Sentence length](r48/R43-TP237-cal-tempo-deep.md) | 1 of 100 shuffled and 4 of 100 style controls | 0, 0, 100, 100 at .25, .5, 1 and 2 words | First recovery at one word per sentence. The .25 condition gave 100 opposite calls. |
| [Writer share](r48/R43-TP237-cal-person-deep.md) | 4, 7 and 7 of 100 across three controls | 100, 100, 100 at spread 1.25, 1.5 and 2 | Even the smallest change saturated the check. Recovery did not rise. Increasing noise alone gave 100 opposite calls. |
| [Switching](r48/R43-TP238-cal-deep.md) | 0 of 100 single-regime sets and 100 of 100 smooth-drift sets | At .5, 1 and 1.5 SD, two states gave 0/100/100 and 97/100/100. Three states gave 0/100/100 and 20/100/100. Within each pair the stay probabilities are .90 and .97. | 100 false calls exceed the expanded limit of 20. Real state assignments and extra state counts remain closed. |

## Reader traffic and verification before the outage

[Job B](r48/R43-B.md) finished at **10:18:07 Pacific**. Its [first active hour](r43/dec21a/JOB_B_FIRST_HOUR.md) covered 9,662 sides, including 8,746 valid marks. The full run returned **35,798 valid answers on 39,535 sides** at 9,344 sides per wall hour. The 465 retained pilot marks bring coverage to 36,263 of 40,000 sides. The other 3,737 remain missing. This supplies the first draw for TP239. The vote comparison has yet to run.

The same GPU worker continued into [job A](r43/dec21a/JOB_A_FIRST_HOUR.md) with the lease held. At 12:48:01 it had saved **7,381 of 158,929** messages, all replies, including **7,212 valid**. Its first active hour covered 2,946, including 2,886 valid. The observed wall rate of 2,954 an hour puts the 20,000-reply minimum around 17:04 today and the roster end around 16:06 Wednesday, December 23. The later non-replies could change that estimate. A serves only TP237-other. The final GPU release remains due after A.

Spark verified every B row against the roster and protocol, the full ledger hash, call durations and count. It verified A through the saved boundary against its separate manifest. The boot identity, process start, frozen scripts, heartbeat and GPU lock matched. Only aggregate receipts left Spark.

## CPU availability at 12:48 Pacific, before the outage

One worker was admitted per CPU lane for the expanded checks. At 12:48:01 W had been dry for 5.72 hours since completing its reserve. On B, **5.31 hours of unarmed time** since B06 count as a dispatch fault because the rule comparison has its inputs. Its new operator snapshot still needs a commit before admission. The ballot and longitudinal comparisons have local fixture checks only. Neither CPU has an armed successor. W has no duplicate comparison due.

Between the first admission and these two starts the gaps between CPU blocks totaled .4762 hours on W and .4796 on B. These totals include building, checks, release and repair. Counting the whole unarmed turnaround into the expanded blocks as a fault gives .0122 hours on W and .1484 on B. The earlier gaps included unfinished operators. No other ready time was isolated from them. This is an interim accounting. All seven required prior TP184 calibrations have sheets, two margins were retained, and [the TP181 audit](r48/R42-TP181-status.md) lists no verified ready roster.

The bind manifest records operator versions at `d137a86`. The original pre-repair W01 dispatcher has its hash, plan and output but its exact file was unavailable for the later source archive. W02 corrected the menu boundary, the subsequent negotiation count matched the whole binding, and both recall checks matched their label counts. The other workstation blocks through W10 have byte-matched source archives.

Local checks of the [remaining methods](r43/dec21a/QUEUE.md) covered a rule rate exactly at one in five, missing marks, reversed ballot sides and a changing reply file. The prefix check refused 19,999 rows, an inconsistent valid count and a changed first-hour hash. At the minimum it read only the completed replies. A reporting check caught an overlong digest question for B. Shortening the question left the receipt and counts unchanged. All 33 aggregate reports agree with their source records.

### Opening estimate

Spark began job B at 06:04 Pacific. The first 100 sides took 40.53 active seconds, about 8,882 sides an hour. At 06:07:57 it had saved 561, including 506 usable answers. The six-field pilot left 135 of 600 unanswered, so the missing roster has 39,535 sides. At that early rate B needs about 4.4 more hours. A is next, approximately 158,929 messages at the earlier 2,885 an hour, about 55 hours. The queue estimate is Wednesday December 23 around 17:40 Pacific, subject to actual throughput and final roster checks. This is an estimate only.

One worker was admitted on each CPU lane. Both released. The reader holds the separate Spark GPU lease. The initial W menu check used session end in place of a display boundary. The preserved zero was a binding fault. The corrected check uses successive strictly ordered eligible prefixes in one session. No fit was repeated. The Windows launch receipt matched after normalizing line endings to the exact Spark serialization. Native identity and the live lease were verified before proceeding.

No study budget, cutoff or protected time share is set. No lane has exhausted the reserve. Forecast coverage for the CPU work remains unmeasured. No display, claim ledger or model default changes.
