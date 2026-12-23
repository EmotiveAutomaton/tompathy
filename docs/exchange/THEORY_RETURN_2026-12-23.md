# Round 44 · December 22 opening and December 23 return

W CPU drained at 17:04:45 Pacific and Spark CPU at 17:27:43 on December 22. W GPU stays reserved. Spark GPU is running Round 43 job A. One Round 44 replication still depends on it.

[Registration](r44/dec22a/REGISTRATION.md) · [Live table and reports](r44/dec22a/ROW_STATUS.md)

## December 23, 02:13 Pacific · What remains

**111,621 of 158,929 messages saved (70.2%).** Of these, 107,712 had all eight readings. The worker, GPU lock, scripts, roster order, first active hour and 11,089 rows saved before the outage all checked out. The [checkpoint](BLOCK_STATE.json) records the hash of the saved rows. The [earlier sentence-length analysis](r48/R43-TP237-other-A.md) stays fixed at 31,181 replies.

**47,308 messages remain.** After Spark finishes, verify the complete roster, earlier hashes, active time and GPU release. Then file the Round 43 reader receipt, final table and closing exchange. Only then can the [one-time repair replication](../../scripts/r44_replication.py) run on Spark CPU. Round 44 closes after that result or a documented lack of eligible replies. No partial result has been used for this replication.

All 42 available reports have matching aggregate receipts, 11 from W and 31 from Spark. They include 12 calibrations, 18 descriptions, ten reports that could not answer their question, one result against the prediction and one miss. The [previous return](THEORY_RETURN_2026-12-22.md) covers the 11 additional Round 43 reports.

| Card | What the filed work supports |
|---|---|
| [TP245 · Speech and framing](r48/R44-TP245-framing.md) | The audio was available. The interpersonal labels could not be linked to individual speakers. Only the separate [timing test](r48/R44-TP245-veto.md) produced a held-out estimate. |
| [TP246 · Pace](r48/R44-TP246-cadence.md) | Both spoken corpora showed slower speech after challenge. Neither rapid writing sample supported a within-writer comparison. |
| [TP247 · Repair](r48/R44-TP247-repair.md) | The first comparison found no clear cooling advantage. The replication on newly scored replies is pending. Writers can recur. |
| [TP248 · Two-option replies](r48/R44-TP248-tally.md) | Too few ballots qualified, even with the wider opening. Votes stayed closed. The [48-draft demonstration](r48/R44-TP248-menu-demo.md) measures template behavior only. |
| [TP249 · Switching](r48/R44-TP249-cal.md) | All five methods missed the strongest planted signals. The zero false calls on drift cannot establish that real switches are absent. |
| [TP250 · Group decisions](r48/R44-TP250-room.md) | Group features helped in AMI and hurt in ICSI. They lost overall, so the engine keeps its existing behavior. |

## December 22, 17:28 Pacific · CPU queue complete

All 42 available reports are filed. The workstation released its final slot at 2026-12-23 01:04:45.471233 UTC and Spark at 01:27:43.334797 UTC. Completed units took 376.82 and 1,091.04 worker wall seconds respectively, excluding launch, failed attempts and time between units. The separate reader's time is excluded. No time or CPU budget applies.

The [cadence audit](r48/R44-TP246-parity.md) and [repair audit](r48/R44-TP247-parity.md) reproduced the registered estimates by direct least squares. The absolute gaps were 3.82 × 10⁻¹⁵ and 5.20 × 10⁻¹⁷. [Speech](r48/R44-TP245-parity.md) has no joint statistic to recompute. The independent design rebuilds share the original row and event definitions.

| Additional null panels | False calls per 500 | Interpretation |
|---|---|---|
| [Speech](r48/R44-TP245-cal-deep.md) | Lexical 3, pitch 2 | The target is still unavailable. |
| [Pace](r48/R44-TP246-cal-deep.md) | Shuffle 17, mirroring 17 | The direction remains opposite the prediction. |
| [Repair](r48/R44-TP247-cal-deep.md) | Shuffle 9, quote 12, activity 17 | No clear cooling advantage. |
| [Ballots](r48/R44-TP248-cal-deep.md) | Spline 11, swap 18 | Power and natural support remain insufficient. |
| [Switching](r48/R44-TP249-cal-deep.md) | 0 for each method on both rivals | No validated detection or rank. |
| [Room](r48/R44-TP250-cal-deep.md) | Shift 0, listener permutation 0 | Opposite signs across corpora. |

The [held forecasts](r48/R44-TP249-smorgasbord.md) used 68,867 distinct turn strings with a pinned local CPU encoder. All five prototypes lost to the drift model on turn and 30-second forecasts. They share a conditional Gaussian output and may miss heavy-tailed changes. The 24 development meetings came from AMI. ICSI's recurring speakers link the entire corpus, so we held it out together and used 24 meetings for the balanced comparison and all 58 for sensitivity. This mixes a change of corpus with the test of transfer. These numbers cannot establish that lexical modes are absent or that audio would reveal them.

**Still open.** The [replication](../../scripts/r44_replication.py) has no slot or launch request. It requires all 158,929 rows, verified native release, the filed R43-A receipt and Round 43 close. The Round 44 closing exchange follows that dependency. TP251–254 remain outside the ready list. No production or ledger change.

## December 22 · descriptions and checks

- [Speech timing](r48/R44-TP245-veto.md) lost .00145 nats per prediction [−.00251, −.00048] on 17,359 assent turns. The target was a later objection opener. The larger synthetic checks gave 3/500 lexical and 2/500 pitch false calls. A parity check of the unmeasured joint gain is impossible.
- [Within the same 114 speakers](r48/R44-TP246-mechanism.md), explicit disagreement without overlap preceded responses .192 words per active second faster than overlap alone [.082, .312]. This exploratory contrast held after dropping single-word replies. It does not reverse the pooled result. Only 61 rapid written triples on W and 48 in the stricter Spark check remained before requiring repeated exchanges. Neither supported the registered comparison.
- [Factual versus warm replies](r48/R44-TP247-hollow-backfire.md) showed no clear difference. [ChangeMyView](r48/R44-TP247-cmv.md) showed +1.53 percentage points [.07, 2.99] for a practical trade-off over blame language in matched discussions. A persuasion award is a different outcome from expressed anger.
- [The two-route demonstration](r48/R44-TP248-menu-demo.md) kept all 48 drafts intact. Its request for clarification matched none of the 48 required actions. The verifier cannot judge whether the two plans help the writer.
- [Worry and anxiety](r48/R44-TP249-anxiety.md) had higher adjusted mixture entropy than sadness and anger, with no clear difference from fear [−.085, +.044]. Only 38 fear reports met the strict intensity rule. In [constructed sequences](r48/R44-TP249-oracle.md) even the true preceding state predicted levels better than filtered changes. A filter may remove the signal under study.
- [Collective pressure](r48/R44-TP250-room.md) lost .00673 nats per decision [−.01258, −.00072] over dyad history on 8,371 checkpoints. AMI gained .00915 and ICSI lost .01806. The volume model did best overall. Keep group pressure out of the engine.

B07 saved the discussion comparison before a cross-process meeting-group lookup failed. B08 resolved the existing folds by membership without assigning any new fold or repeating the completed comparison. The measured first-panel seconds for TP245 through TP250 were .022, .013, .00067, .0056, .086 and .0155. They measure individual synthetic panels and exclude loading.

## December 22 · registered comparisons

All three [adjusted directional tails](r44/dec22a/HOLM.json) are 1. The two estimates use 2,000 cluster refits. The unavailable lead stays in the denominator.

| Question | Decision | Estimate and 95% interval |
|---|---|---|
| [What does speech add?](r48/R44-TP245-framing.md) | Could not say | The joint target lacks an independent speaker-level IPC label. |
| [Do speakers speed up?](r48/R44-TP246-cadence.md) | Against | −.0584 words per active second [−.0958, −.0257] across 235 speakers. Both corpora had a negative sign. |
| [Do repairs cool the next reply?](r48/R44-TP247-repair.md) | Missed | +.00347 [−.00972, +.01665] on the expression score across 1,134 writers. |

The [turn breakdown](r48/R44-TP246-split.md) separates overlap from spoken disagreement. Their signs differ. The [companion plan](r44/dec22a/COMPANIONS.md) tests whether speaker selection explains this. No live behavior changes.

The [drift screen](r48/R44-TP249-cal.md) recorded zero false calls in 100 drift and 100 shock panels for each prototype. All five also missed every strongest planted panel. That makes an absence claim untenable. The [ballot comparison](r48/R44-TP248-tally.md) lacks support even after the allowed widening.

## December 22, 16:52 Pacific · bindings

All seven host bindings for six cards are filed. Source receipts and worker releases were checked. Before a timed trial, the planning estimates below are deliberately broad, in seconds for one made panel. They do not limit work.

| Comparison | Binding and exclusions | Seconds per set, projected |
|---|---|---:|
| TP245 | 1,652 linked sides, 483 first-person sides from 132 speakers. Two prompt roles cannot be tied to separate rated speaker outcomes. Joint lead gets tail 1. | 0.02–1 |
| TP246 | AMI 188 speakers, 9,301 challenged and 11,177 routine triples. ICSI 47, 9,918 and 9,246. | 0.01–1 |
| TP247 | 90,862 eligible edges. 12,361 direct-reply triples after blank and marked quote exclusions. Action 736 from 615 writers, warmth 794 from 642, blame 216 from 182, factual 4,501 from 2,570. | 0.01–1 |
| TP248 | Two draws of 20,000 ballots. Too few eligible pairs at both 240 and 360 characters. Suppress small cells. No votes opened. | 0.01–1 |
| TP249 | 24 AMI and 58 ICSI meetings in range. 38,335 rapid gaps. Worry Waves has 1,152 rated entries. ISEAR has 7,666 records without a distinct anxiety label. Crowd-enVENT has 6,600. | 0.2–30 |
| TP250 | 3,487 AMI and 4,884 ICSI checkpoints across 236 meetings. ICSI stays together in one held fold. | 0.02–2 |

W01 encountered IEEE float WAV format 3. W02 verified format and frame lengths, preserving W01 and the sources. The speech calibration can test protection against individual voice differences. A successful simulation cannot supply the missing interpersonal labels. The room forecast observes the first 15 seconds of response and freezes there to avoid using future objections as inputs.

Reader A replication and the closing leaf wait for the full earlier pass, its verified release and Round 43 close. No change to the engine, evidence ledger or live defaults.
