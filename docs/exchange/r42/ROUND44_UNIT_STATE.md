**Workstation CPU active since 17:51:39 Pacific. Spark CPU active since 17:49:29 Pacific. Neither lane is dry.**

# December 15 · Friday packet inventory at 23:20 Pacific

The [packet](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md) and [addendum B](../../../TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md) are registered together at `5938f02d99aa73cddcb409f3b12ce36d556a8d92`. The December 9 and 12 lists still govern their unfinished work. [CPU registration](block-91/armed.json) · [Spark reader registration](block-92/armed.json) · [First checkpoint](block-92/checkpoint-dec15-r44.json) · [Aggregate reports](../r48/) · [First return](block-95/checkpoint-dec15-first-return.json) · [Current checkpoint](block-95/checkpoint-dec15-2319.json) · [Spark CPU](block-94/spark_cpu.json) · [Workstation CPU](block-95/workstation_cpu.json)

Both CPU lanes have completed TP183. The earlier idle intervals began at 12:06:56 on the workstation and 11:57:49 on Spark. Blocks 91, 93 and the current blocks began locally at 17:04:23, 17:44:48 and 17:51:39, and on Spark at 17:04:17, 17:44:41 and 17:49:29. Turnaround gaps with ready work were 17:40:42–17:44:48 and 17:45:07–17:51:39 locally, and 17:41:12–17:44:41 and 17:44:54–17:49:29 on Spark. They cover verification, binding, construction and repair. No second scoring process was started on either lane. “Runnable” means eligible or queued for a subsequent dispatch. “Blocked” names the dependency and who can clear it. A dash means no complete timed run. Times are wall minutes. A supplied example never supplies a new study margin.

## Decisions and checks

* **Coping opens under IE.** Of 1,094 joy reports, 40 had no usable coping code. Counts on 1 through 5 were **117, 10, 57, 651, 219**. The last two account for 870 of 1,054 (82.54%), above two thirds. Use 1 for powerless and 5 for able. The names of the five codes come from two papers read second hand, and the data confirm only that the joy reports fall on codes 4 and 5. Intensity stays in stored order with direction unknown. [Decision](../r48/R42-TP185-coping-table.md)
* **The reader lists match.** Both machines independently recovered the same 1,650 ordered IDs and the same masked input. [Q91](../r48/R42-Q91.md) took 7.15 minutes. It returned 1,555 valid triples (94.24%). The four length quarters lost 1, 5, 19 and 70. The prompt was kept whole. The writer agreement gate has no result yet.
* **Previous block.** The [336-writer disjoint-word check](../r48/R42-TP181-TP39-disjoint.md) gave .25645 on W and .25711 on B. This exploratory check of repeatability across different feeling words closes the sensitivity branch. A new source with independently measured outcomes would change the question. [TP181-status](../r48/R42-TP181-status.md) accounts for 17 prior controls, 18 rows with subsequent reports and 15 pending rows out of 50. A partial report keeps its own coverage limit. Six blog rows await reader coverage.

## CPU work

| Unit or units | State | Minutes per unit | Evidence or next dependency |
|---|---|---|---|
| TP183-qualify-workstation | Landed | 36.3128 total | [All four selftests and example calls passed](../r48/R42-TP183-qualify-workstation.md). Selftests 0.4046, adds 22.2167, diff 3.0833, kinds 7.8833, labels 2.3667, calls 0.3127. Four exact matches. |
| TP183-qualify-spark | Landed | 36.9104 total | [All four selftests and example calls passed](../r48/R42-TP183-qualify-spark.md). Selftests 0.3624, adds 24.4500, diff 3.6333, kinds 6.1333, labels 2.0333, calls 0.2363. Four exact matches. Lead has no separate reference table on either host. |
| TP181-status, TP184-bind | Landed | — | [Audit inventory](../r48/R42-TP181-status.md) and [nine shapes](../r48/R42-TP184-bind.md) |
| TP184-cal-forum, TP184-cal-stories | Landed by reuse | No new run | Preserve the original qualifying calibrations. |
| TP184-cal-waves-events | Landed | 195.2274 | [511 writers](../r48/R42-TP184-cal-waves-events.md). Margin .067615, smallest recovered gain .186565. |
| TP184-cal-support | Landed | 113.3174 | [1,104 writers](../r48/R42-TP184-cal-support.md). Margin .049282, smallest recovered gain .088354. |
| TP184-cal-waves | Landed | 125.2615 | [1,152 writers](../r48/R42-TP184-cal-waves.md). Margin .061062, smallest recovered gain .103457. Separate from the life-event panel. |
| TP184-cal-coso | Running | — | Spark since 21:04:59 Pacific |
| TP184-cal-events | Runnable | — | Queued on Spark after CoSoWELL |
| TP184-cal-negotiation | Running | — | Workstation since 21:50:25 Pacific |
| TP184-cal-talk | Runnable | — | Queued on the workstation after negotiation |
| TP184-reread | Blocked | — | Engine, four margins pending. The comparison code requires the complete tables, retained original panels and qualified lead operator. |
| TP185-bind, TP185-coping-table | Landed | — | [Aligned reports](../r48/R42-TP185-bind.md) and IE decision above |
| TP185-cal-cause, TP185-cal-expect, TP185-cal-coping | Runnable | — each | Engine, three separate source shapes |
| TP185-cause, TP185-expect, TP185-coping, TP185-halves, TP185-replay | Blocked | — | Engine needs the respective source margins and the primary coefficient table for the independent replay. |
| TP185-table-other, TP185-table-self, TP185-table-expect, TP185-table-intensity, TP185-table-pleasantness, TP185-first-other_responsblt, TP185-first-self_control, TP185-first-predict_conseq | Runnable | — | Engine descriptions. Blame accompanies anger. No onset claim. |
| TP186-bind | Landed | — | [All 1,200 events match](../r48/R42-TP186-bind.md). Each has five onlookers. Median single-onlooker and writer shared fractions are .406958 and .340045. |
| TP186-cal-full, TP186-cal-on | Runnable | — each | Both designs are in the same registered simulation behind TP185. ON checks the joint result and receives no second run time. |
| TP186-full, TP186-full-halves, TP186-on, TP186-second | Blocked | — | Engine needs the corresponding design and sensitivity. The full panel alone cannot decide the branch. |
| TP186-b-bind | Landed | — | [Seven tag heads](../r48/R42-TP186-b-bind.md) |
| TP186-b-cal | Runnable | — | Engine, second source |
| TP186-b-fear, TP186-b-disgust, TP186-b-anger, TP186-b-sadness, TP186-b-shame, TP186-b-table, TP186-b-halves | Blocked | — | Engine, second-source calibration and contrasts |
| TP187-bind | Landed | — | [Chosen feeling present](../r48/R42-TP187-bind.md) for all 6,000 onlooker rows |
| TP187-build | Landed | 0.009268 | [Five constructed checks](../r48/R42-TP187-build.md). A calibration must use independent outcomes. |
| TP187-nearest | Runnable | — | Engine, use the 6,000 onlooker choices. No gradient inference. |
| TP187-cal | Blocked | — | Engine, finish the independent planted worlds and whole-writer interval implementation. |
| TP187-gradient, TP187-gradient-halves | Blocked | — | Engine, both require calibration. |
| TP188-build | Landed | 0.025032 | [Eleven input shapes and constructed designs](../r48/R42-TP188-build.md). Both sources have ten readings and retained rotation inputs. |
| TP188-cal-first, TP188-cal-second | Blocked | — each | Engine, finish and check the 20-repetition driver at the two size extremes of each source. |
| TP188-anger-first, TP188-fear-first, TP188-sadness-first, TP188-shame-first, TP188-pride-first, TP188-disgust-first, TP188-halves-first | Blocked | — | Engine, first-source rotation inventory and sensitivity |
| TP188-anger-second, TP188-fear-second, TP188-sadness-second, TP188-shame-second, TP188-disgust-second, TP188-halves-second | Blocked | — | Engine, second-source calibration. With intensity direction unbound, report descriptions only. |
| TP188-lattice-boredom, TP188-lattice-guilt, TP188-lattice-joy, TP188-lattice-no-emotion, TP188-lattice-relief, TP188-lattice-surprise, TP188-lattice-trust | Runnable | — | Engine, descriptive rotation bands only. |
| TP189-bind, TP189-list-B, TP189-list-W | Landed | — | [Scale and cut](../r48/R42-TP189-bind.md), [B](../r48/R42-TP189-list-B.md), [W](../r48/R42-TP189-list-W.md) |
| TP189-cal, TP189-gate-B | Runnable | — each | Calibration is in Spark block 94. B gate code is prepared for the next CPU boundary. No writer comparison yet. |
| TP189-gate-W, TP189-agree | Blocked | — | Engine needs G64. T8 approved once G64 ends. |
| TP189-test-B, TP189-adds-B, TP189-test-W, TP189-adds-W, TP189-rule7 | Blocked | — | Engine, each reader needs its own passing gate. If both fail, close without reading the marks. |
| TP190-bind | Landed | — | [43 SINGLE labels, 12 direct candidate assignments](../r48/R42-TP190-bind.md). The TP160 events outcome table is absent on Spark. |
| TP190-build | Landed | 0.000283 | [Synthetic deletion and rank checks](../r48/R42-TP190-build.md), 12 positions and six distinct source-tag combinations. The build receipt covers these checks only. |
| TP190-cal, TP190-share | Blocked | — each | Engine, complete the TP163 and TP171 score audit, source shares and interval width binding. Close with a table below 12 eligible outcomes or if no size can be recovered. |
| TP191-bind | Landed | — | [Original sign and counts](../r48/R42-TP191-bind.md) |
| TP191-build | Landed | 0.000219 | [Synthetic balancing check](../r48/R42-TP191-build.md). All four conditions balanced retained cells. |
| TP191-cal, TP191-match | Blocked | — each | Engine, finish the weighted contrast and writer rematching before testing recovery. The same-source direction remains provisional. |
| TP192-bind | Landed | — | [Installed families](../r48/R42-TP192-bind.md). Stop here by instruction. |
| TP192 second family, gate and refit | Blocked | — | Curator must name a reader. No installation or T10. |
| TP193-dated | Landed | — | [337 file keys](../r48/R42-TP193-dated.md) in eight files. No series of twenty rated narratives. IDs and published cohort still need reconciliation by data collection. |
| TP193-blogfields | Landed | — | [681,288 posts](../r48/R42-TP193-blogfields.md), no structured mood field. Zero writers and zero posts meet the added criterion. |
| TP193-traits | Landed | — | [No complete feedback, trait and subsequent competence binding](../r48/R42-TP193-traits.md). A future source belongs to data collection. |
| TP193-early-late | Runnable | — | Engine, CPU draft prepared for Spark. Its 40 cells must reproduce the alternating controls before reporting the dated differences. Not dispatched during the active calibration. |
| TP193-early-late-rot | Blocked | — | Engine, last dry-lane item after the early/late check, subject to the addendum cap |
| TP193-drift | Blocked | — | Engine, Q85 coverage of the 852 priority writers |
| TP194-arm, TP194-raw | Runnable | — | Engine, omit and count undefined draws. Withhold corrected interval if at least 1% are undefined. |
| TP195-list | Landed | — | [74 asking-side wins in 294](../r48/R42-TP195-list.md) |
| TP195-length | Landed | — | [437 and 483 contrasts](../r48/R42-TP195-length.md). Short minus long was +.00218 and −.02554. Neither interval excludes zero. |
| TP195-cal | Runnable | — | Prepared for Spark. Use only the eligible count and a two-sided exact binomial interval. The fit and finish still require the gate. |
| TP195-gate, TP195-fit, TP195-finish | Blocked | — | Engine needs T9 after G65. Both downstream units require a passing gate. Finish is descriptive. |
| TP196-bind | Landed | — | [16,855 decisions examined](../r48/R42-TP196-bind.md). Unique insertion matches survive for 2,510 decisions without a trusted logged choice. Engine still needs a verified match to the original 234 targets. |
| TP196 local arms, frontier arm | Blocked | — | Local arms follow the listed readers and require corrected labels. Curator closed the frontier arm. |

## Readers and carried work

| Job | State | Evidence or next dependency |
|---|---|---|
| Q91 | Landed | Exact release and every saved answer verified. Reader coverage only. |
| Q92 | Landed | [19,895 of 20,300 valid](../r48/R42-Q92.md). Finished at 18:36:29 Pacific after 71.07 elapsed minutes. The original 600-item gate still requires G65. |
| Q85 | Running | Resumed at 18:36:29 after Q92. All 32,778 prior readings matched. 45,761 of 304,346 saved and valid at 23:20. |
| G58 | Running | Original worker. At 23:20, 74,581 of 190,368 saved and 73,638 valid. |
| G64, G65 | Blocked | Engine, in that order at G58 exit. No early handoff. |
| G59, G60 | Blocked | Engine, retained behind G65 |
| TP177-agree | Landed | [26 of 31 complete subject labels agree](../r48/R42-TP177-agree.md), kappa .687. Time is constant, so its kappa is undefined. |
| TP177-sort | Runnable | Engine, require six agreed outcomes per label, 2,000 within-source permutations and separate prospectively eligible comparisons. |
| TP165, Q87, Q88 | Blocked | Data collection thread, pending rater source. Takes priority over unstarted work once staged. |
| TP170 | Blocked | Engine, Friday's scheduled closing table includes this leg. |

### Implementation record

The workstation source projection retained only the study keys and the requested event and answer columns. The initial native handle needed pointer width. The checked temporary output now uses a same-directory rename after validation. Neither change altered a response. All 7,666 reports aligned. The two hosts used independent source reads for the roster. The Spark filler yielded only after saving the in-flight answer. Its original data and checkpoint remain private. The 23:15 Pacific check arrived at 23:19 on December 15.

The first Spark attempt at TP193-dated lacked pandas. A CSV projection replaced that dependency. Because the responses are categorical, a separate presence count verified the four columns without assigning response values. TP195-length first encountered a serialized turn boundary that did not recover the request. Reading the first element of the original request array on the same host recovered the two registered sets. Both failed attempts remain in block 93, and each repair ran once in block 94. No inference or scientific gate was repeated. The four constructed build times above are totals for each fixture pass. At the first return no source-specific margin had finished. The original Friday closing time remains unchanged.


### December 15 late check

The three new margins use 3,660 simulated panels in all. The [late return](../THEORY_RETURN_2026-12-18.md) distinguishes simulation time from worker time. The Spark terminal receipt omits the live worker flag. The filing check used the original boot ID, process ID, start ticks and exclusive lock handoff to verify exit. The filing step alone was retried. No simulation ran twice.

The [TP184 comparison](../../../scripts/w39_week42_r44_reread.py) binds the original TP173 roster and verifies every original estimate and operator decision before applying the source margins. The [TP195 calibration](../../../scripts/w39_week42_r44_clarity.py) removes the first-draw gate rows before matching the second draw. For the unspecified interval convention it uses the two-sided 95% exact binomial interval, requiring a strict upper endpoint below half. With zero eligible battles or insufficient precision even at zero wins, no qualifying share is reported. No clarity-conditioned votes were read. Twelve targeted checks passed, including comparison with the exact interval for every possible count from zero through 294.

The confirmed [Q92 coverage](../r48/R42-Q92.md) makes missingness by length relevant. The existing TP195-length and gated TP195-finish comparisons already address selection by length and clarity. A further panel would need independent coverage of long requests. No extra reader run, allowance change or new outcome test was added. The three TP184 calibrations feed the registered reread. The next check is scheduled for 05:15 Pacific on December 16.
