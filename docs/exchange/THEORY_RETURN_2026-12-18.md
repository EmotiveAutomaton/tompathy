# Round 42 · December 10–18

**Thursday, December 10, 06:10 Pacific. All four lanes are active. Spark is reading Q79 and replaying the controls. The workstation is reading G49 and running the corrected three-source calibration.**

Only **finished** qualified for the Arena vote comparison. On the 465 answer sides both readers scored, κ was .6771. Readers B and W gave 344 and 375 positive answers. Compliments were too rare (10 and 19 positive answers). Agreement with the asker missed both thresholds. The flattery analysis closes here. The result opens a test of whether a finished answer wins the vote; that test has no result yet. [Every unit and job](r42/UNIT_STATE.md) · [Field-by-field gate](r48/R42-TP162-gate.md)

## Landed work

| Unit | Observation | Scope |
| --- | --- | --- |
| TP166 · negotiation length control | The preserved 2,000 paired draws give intervals for 45 of 50 comparisons on 2,060 roles in 1,030 dialogues. Five contain an undefined draw. | The sheet prints every observed contrast, available interval and missing-draw count. This was the single carried retry. [R41 sheet](r48/R41-TP156-TP139-negotiation-W.md) |
| TP166 · forum agreement | Both readers scored 49,491 of 53,628 matched replies. Need κ = .421211 and direction-of-change κ = .421702. Both were missing on 4,137 replies. | Descriptive agreement between readers. This comparison has no external human key, interval, threshold, rotation or shuffle rule. [R41 sheet](r48/R41-TP154-forum-need-agreement.md) |
| TP167 · selftests | `op_lead`, `op_blocks` and `op_rater` each passed on Spark and on the workstation. All six used the bundled files. | Constructed checks. Full replay started on Spark; table comparisons are pending. [Selftests](r48/R42-TP167-selftests.md) |
| Q86 · frozen encoder | Zero new encodings. The 384-dimensional vectors, ten channel outputs and nineteen tags were verified for 11,775 CoSoWELL narratives, 7,299 Worry Waves texts, 1,104 need-support episodes and 2,779 recalled stories. | The 6,600 recalled events retain their earlier cross-host bindings. The inventory measures feature availability. [Receipt](r48/R42-Q86.md) |
| Q78 and G48 · six-field pilot | 300 blind battles per reader. B returned 465/600 valid in 457.1 active seconds; W returned 465/600 in 451.0. Both native workers exited and released their leases. | Individuals are not identified. Coverage alone qualifies no mark. The gate requires κ ≥ .60 and at least 30 positive answers from each reader. [B](r48/R42-Q78.md) · [W](r48/R42-G48.md) |
| TP162-gate | Finished passed. Compliment reached κ .6097 and missed the positive-count floor. Says_right reached .4138. Warmth reached .3744 and is omitted. Asks_back reached .8430 in its descriptive role. | A reader-agreement gate has no registered interval, shuffle, or rotation band. All six contingency tables and the prior kappas are filed. [Gate sheet](r48/R42-TP162-gate.md) |
| TP166 · negotiation, reader B | On 2,060 roles, the overall direct contrast was −.0189 [−.0461, −.0049] against .0596. Through topics it was −.0372 [−.0643, −.0211] against .0341. Both missed, with 0/200 shuffle passes each. | These are the parent’s made-world margins. Each assignment result remains undecided. Global identities are unavailable. [R41 sheet](r48/R41-TP139-negotiation-B.md) |
| TP166 · negotiation agreement | Both readers scored 11,918 of 11,919 turns from 1,030 dialogues. Need κ was .6374 and change κ was .5471. | A descriptive comparison on shared turn IDs. Human accuracy requires external labels. [R41 sheet](r48/R41-TP154-turns-need-agreement.md) |
| TP166 · money on blog openings | 304,344 overlapping valid openings from 5,426 writers. The readers paired money and competence on 3,634 of 101,649 openings marked with either, 3.58% [3.42%, 3.72%], using 2,000 whole-writer resamples. | The sheet gives all six other-need comparisons and the full table. These categories describe text. [R41 sheet](r48/R41-TP147-paired.md) |

Ten sheets bring the results inventory to 485. The five carried studies retain their Round 41 names. [Results digest](HELD_RESULTS_DIGEST.md)

## Registration and source checks

The packet, preflight ZIP and R42 handoff were committed together as `32bcae1520e25fb5cfdf22b0e7ce91eb2766935c`. All 33 ZIP members matched on both machines. The lock now ends at `1797868800`, Monday 21 December at 08:00 Pacific. The dispatchers route the registered card and job IDs through `scripts/w39_week42.py`. The search order is `WEEK/bundle42/ops`, `WEEK/bundle41/ops`, `WEEK/bundle40/ops`, then `WEEK/bundle/ops`. [Packet](../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md) · [Handoff](THEORY_HANDOFF_R42.md)

The project instruction now reads “The current packet is `TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md`, registered by its own commit, with amendments HB to HI.”

Crowd-enVENT supplies 6,000 human rating rows from 1,217 readers on 1,200 events. Every event has five distinct readers. All 21 appraisal fields, including both pleasantness and unpleasantness, and the separate intensity field have 6,000 observations. [Field binding and source hashes](r42/CROWD_ENVENT_READER_BINDING.md)

Round 41 G47 ended Tuesday at 17:26 Pacific after a local reader-service connection refusal. Its partial output contains 141,908 valid readings among 143,233 saved responses of 391,294. The full-panel talk-page fit remains blocked. Round 41’s TP150 closing table retains its own first wake at or after Friday 11 December at 20:00 Pacific. [Previous return](THEORY_RETURN_2026-12-11.md)

## Transfers

| Transfer | Leave and actual use |
| --- | --- |
| T1 · eight appraisal fields | Approved. Spark already held B and W for the three historical sources. After the workstation’s CPU slot became free, it received B’s historical scores for 606 Worry Waves event texts and 1,104 need-support episodes. It already held both recalled-event panels. The first 481 G49 answers reached Spark and the first 481 Q79 answers reached the workstation. The transfer included only opaque text IDs and eight ratings or missing values. |
| T2 · six pilot fields | Approved and used. All 600 Q78 answer-code rows reached the workstation for pairing with G48. The ordered answers are bound to their original protocol and receipts. |
| T3 · rosters | Approved and used. The workstation received the 49,395-ID sentence order, 26,282-ID forum roster and opaque writer/text pairs for the 606 Worry Waves and 1,104 need-support historical rows. The talk sample and full roster follow their source binding. |
| T4 · missing text | Approved and used for the 2,779 recalled stories and 23,485 missing sentences. The workstation already held the other 25,910 sentences and all 11,775 CoSoWELL narratives, including the 2,943 outside TP117. |
| T5 · carried codes | Approved and used. G45’s 53,628 forum-reply codes reached Spark, Q75’s 11,919 negotiation-turn codes reached the workstation, and the Q45 blog codes were joined to the workstation’s capped order of 304,365 openings (304,346 valid). |

## Lane timing and block records

All times below are Pacific. These are provisional clock-time estimates from the first minutes of the appraisal jobs. The six-field pilot took less than eight minutes on either machine and measures a different task. No full hour of the appraisal job was available when this return was compiled.

| Lane | Saved / scheduled in current job | Elapsed | Rows/hour | First-reader passes end | Listed first and second passes end |
| --- | ---: | ---: | ---: | --- | --- |
| Workstation | 1,401/2,779 (1,391 usable) | 31.2 min | 2,695 | Sat 12 Dec 09:28 | Tue 15 Dec 08:06 |
| Spark | 1,401/8,536 (1,396 usable) | 31.6 min | 2,657 | Sun 13 Dec 08:29 | Mon 14 Dec 17:21 |

These baseline estimates extend the current source’s measured pace across later sources and assume continuous admission. Both preliminary rates are slower than the packet’s 3,000-plus rows/hour estimate. Q84 now has priority at the next wake. The earlier pilot on a different prompt would add roughly ten hours on Spark; this week’s expansion asks just one answer question and one prompt question, so its timing will be measured directly. G59 would add roughly 2.5 hours if its missing local input arrives. Gaps between blocks, PRISM and open-ended fillers have no measured finish time. Neither first pass currently projects past the Friday 18 December closing table.

| Block | Pacific | What ran |
| --- | --- | --- |
| 01 | 05:27 | Four lanes started. Spark verified the encoder holdings, both readers ran their pilots, both CPUs checked operators, and the workstation completed the carried negotiation retry. [Arm](r42/block-01/armed.json) |
| 02 | 05:38 | Spark armed Q79 → Q80. The workstation armed G49 → G50 → G51. Both native GPU workers and their shared device leases were verified. [Arm](r42/block-02/armed.json) |
| 03 | 05:40 | Spark filed the paired forum comparison, reached a calibration input mismatch, and started the mandatory replay. The workstation armed TP162-gate and three carried comparisons. Its measured available commit was 15.56 GiB against 31.44 GiB required, with four counted leases. [Arm](r42/block-03/armed.json) |
| 04 | 06:04 | After all four workstation CPU units exited and released their counted leases, the corrected calibration started under a fresh counted lease. The TP161 writer, text, unmapped-tag and plain-feature arms follow in order. [Arm](r42/block-04/armed.json) |

Before the Round 42 arm, each lane spent about 16 minutes in registration and intake from the delivered 05:11 wake. Between the pilot exit and its next GPU start each GPU spent about three minutes idle. Between the initial CPU work and block 03, the workstation was idle about 12 minutes and Spark about 13 minutes during source and queue binding. The workstation CPU then waited for counted admission from 05:40 to 05:56, ran all four short jobs, and spent about four minutes between its 06:00 exit and the calibration start at 06:04. Neither CPU queue ran dry.

**Calibration repair.** TP163-cal initially applied outcome availability to the Worry Waves agreement roster. That yields 603 impact-rated events from 509 writers. The full reader overlap is 606 texts from 511 writers. The corrected intake verified those counts on each host, along with 1,104/1,104 for need-support and 6,600/2,379 for recalled events (texts/writers). All rows in the three panels have both readers’ ratings. The Spark attempt stopped before the first simulated world. The workstation now runs the original supplied simulation with the corrected intake. Margins are pending.

**Next GPU handoff.** Spark verified the 20,000 blinded Arena battles for Q84, including both the original 300 and the first 5,000. The expanded order has SHA-256 `4bc7b8f484efcea6b61c4a2f68314b48facb09d293f1d9bba94c6be354fa26b5`. At the next wake Q84 takes priority, with the current appraisal pass parked at a durable row boundary and resumed afterward. The expansion uses the same single qualified answer question throughout; the original six-question pilot stays separately bound. **G59 is blocked on the curator’s local source.** The existing delivery receipt names a Spark stage. The workstation received only the original 300 blinded battles. Arena text is outside T4, so the workstation proceeds with its registered appraisals. Receiver code is ready for an independently staged local release.

The six-hour scheduler retains a single check, next at **11:15 Pacific on Thursday, December 10**. This wake was delivered; the next is scheduled. The PRISM rater study is waiting on the data collection thread’s staged source marker. All other dependencies and choices are in the inventory. [Unit and job inventory](r42/UNIT_STATE.md)
