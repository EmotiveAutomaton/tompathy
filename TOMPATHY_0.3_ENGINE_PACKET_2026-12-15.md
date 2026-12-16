# ToMpathy 0.3 engine: packet of 15 December 2026 (Round 44)

*From the curator's analyst. This is the queue for this repository until the closing table of Friday 18 December. The packets of 9 and 12 December stay in force for anything still running or unfiled under them: nothing here cancels a running or queued job, and the lock (`END = 1797868800`) is unchanged. Read at branch `codex/0.3-engine`, 8353301. The bundle is `PREFLIGHT_2026-12-15.zip`.*

## 0. Read first

**What this is.** The results thread's handoff of 15 December (`THEORY_HANDOFF_2026-12-15.md`; this repository holds lines U1.4(a), U2.2 to U2.6 without U2.4(c), U4.1 to U4.6 and fillers 2 and 4), cut into cards, with a second model's review of that round judged claim by claim (section 10 says where each of its points went). The curator's ask, as the handoff quotes him: "set up a comprehensive set of tests that can end sometime in the next three to four days. We want to be done before Saturday morning, if possible, so I can set up and run up another one". His words on cost, from the same handoff: "You can use a little bit more credits than normal. Don't go nuts since we're going to try to do this twice."

**Sizing, in hours.** At 05:49 Pacific on 15 December each CPU lane held one unit (an audit row and a second-reader transfer) and the unit table listed nothing behind them but two source contrasts. A unit *can start today* when it, and the chain of this agent's own CPU units before it, needs nothing from a reader lane, from the curator or from another party; a calibration that follows its own bind counts. This packet holds 88 such units on its cards. The seventeen audit rows that have no sheet are not counted: the repository's own state file calls them blocked, and unit TP181-status says on what (section 4). A further 18 units wait on this agent's own reader jobs, bindings or calibrations (section 5 says on what), 9 lines wait on the curator or another party (zero hours), and there are 4 reader jobs. At the pace of the last leg (2.07 reports an hour over 61 hours, both lanes together) the units that can start today are about 43 hours of sessions, and about 51 if everything behind this agent's own work opens. From Tuesday evening to the closing table is about 74 hours, and to Saturday morning about 86. So the cards do not fill the days on their own, and this repository has no filler that is known to run: amendment ID says what a dry lane starts. The longest CPU work is TP184's calibrations, up to nine, about 2.0 lane-hours each at 1,000 writers by the measured replay of 12 December and about 31 in all if every source is rerun. The delivery note gives the curator these figures as they are.

**Six-hour blocks.** Each CPU block opens with the next card in the order of section 6, keeps a card and its calibration in one block or the next, and names its filler from amendment ID's list.

**New in the bundle** (each operator has a selftest; every made world was run twice with identical output):

| File | Question | Made world |
|---|---|---|
| `pf_adds.py`, repaired | how large an add can come from nothing beside a noisy meter. The script of 12 December refused a measured weight below zero; this one takes either sign and uses its size | itself. Run here with both weights given below zero, every row equals the table of 12 December |
| `op_pairs` | inside a person, is an answer on an ordered or yes-or-no scale higher for her event of one feeling than of another, with nothing assumed about floors | `pf_labels.py` |
| `pf_kinds.py` | can `op_blocks` tell need content from tags that read her own ratings more cleanly, when the score is which feeling an event was written for | itself, on `op_blocks`, in two designs |

Carried byte for byte: `op_blocks`, `op_diff`, `op_lead`, `pf_lead.py`, and `pf_diff.py` of 12 December, which cards TP186 and TP189 run at their own shapes.

**Not built here.** The made worlds of TP187 (the gradient to a corner), TP188 (strength inside a kind), TP190 (the share test), TP191 (matching) and TP195 (votes on unclear requests) are this agent's to build, each to the recipe on its card, and each card's calibration decides whether real data is read.

## 1. Terms

- **Made world.** Invented data in the card's own form, with a known thing planted or nothing planted. A test is read only against what it did there.
- **Margin (m).** The size a reading reaches where the thing asked about is absent, at the source's own shape. **Smallest size found (s).** The smallest planted size the made world met at the margin in at least four worlds of five.
- **Plain features, the meter.** A text's or a writer's log word count and a reader's pleasantness (pleasantness less unpleasantness).
- **Add.** Skill of the plain features and the reading together, less skill of the plain features alone.
- **Rotated band.** The same quantity computed with random rotations of a head in place of the head: what a reading of the same richness gives when it is about nothing in particular.
- **What the engine has:** seventeen need tags among nineteen tags, and ten channel readings.
- **Her ratings.** What the writer of an event answered about it herself. **A mark.** What a reader answers about a text on a closed question.
- **Onlookers.** Readers of the first source: each of 1,200 recalled events was rated on the 22 scales by five people who did not write it (R42-TP176-bind).
- **Log odds.** The unit of `op_pairs`: how much one feeling's event, against another's, raises the odds of a higher answer inside the person.
- **Description.** A unit that registers no direction; it earns no mark on the map.
- **Status.** The need formerly labelled Respect.

## 2. Rulings and amendments

The rulings and amendments of 9 and 12 December (HB to HI, HN to HS) stand. Added:

- **HX. The handoff's new rules and standing asks hold on every card.** Rule 4: no test is built only to settle the curator's reading against a thread's; where a card prints such a contrast it is a description. Rule 7: blame is something RAGE does. Her answer, or a reader's mark, on who caused an event is reported as what goes with anger and is never written as what sets it off. Standing asks: (19) a floor is a confound. The handoff states it for a trait or a feature in a diary; the analyst extends it here, so yes-or-no and short-scale answers are read with `op_pairs` or as shares, not as straight-line slopes; (21) a reader's new mark is gated against the writer's own answer before it is read (TP189); (22) every quotation names its speaker and its file, and a sentence from a second model is never the curator's; (23) three outcomes for every registered reading.
- **HY. Operator words.** `op_pairs.verdict` returns the word itself; `op_blocks.verdict`, `op_diff.verdict` and `op_lead.verdict` return a dict whose `verdict` is the word and whose `reason` is printed beside it. `met` is reported as met. `missed` is reported as missed, with the size ruled out. `undecided` is reported as could not say. `void` is reported as void with the operator's reason; it is not a miss and not a could not say. `op_blocks` returns missed in two cases, and its reason says which: the interval's upper end is under the margin, which rules out that size; or the gain is clear of zero and not above the rotated band, which is the handoff's "inside the band" and rules out no size. The report says which it was. Where a handoff loss rule has two outcomes, the third is the analyst's reading of standing asks 17 and 23, and the delivery note lists it among the choices the curator can strike.
- **HZ. Display, from the handoff.** After TP184: fewer than three of the eight adds clear their margins, and the readings come off the display beside a meter on the sources that do not clear, while need tags and worry stay; three or more, and the readings are shown beside a meter as the kind of event. After TP187 and TP188: if the gradient and the ranking both fail, a channel reading is shown as a kind and never as a strength. No display changes on one card.
- **IA. Reader order.** Nothing here stops a running job. On lane B the filler Q85 yields, as its own rule says, to Q91 and then Q92. On lane W, G64 (about half an hour) and then G65 (minutes) run when G58 ends, ahead of G59, or earlier at a checkpoint of G58 that the agent judges loses no saved answer; the packet does not ask for one.
- **IB. No copy between the two hosts without the curator's line.** Each card here is cut so that its gates and registered readings run on one host with what that host already holds. The only units that need coded answers from both readers on one host are named as transfers T8 and T9 in section 5 and in the delivery note, and they wait there. A third copy, T10, is named there for TP192 in case its second reader is installed on the host that does not hold reader B's marks. The copy of the paired codes asked on 12 December (R42-TP177-agree) still waits too.
- **IC. The repaired add.** For TP184 the wrapper's check that stopped a calibration when a measured weight was below zero (`scriptAcceptsWeights`) is taken out: the repaired `pf_adds.py` accepts either sign. Where a source has several scores, `PF_BV` and `PF_BL` are the root mean square of each coefficient over the scores, not the median of signed coefficients. Both faults were the analyst's, in the bundle of 12 December; the corrections addition records them.
- **ID. The dry line.** The first line of every return states for each CPU lane whether it is dry and since which hour, as amendment HR asked, and a dry CPU lane starts, without asking and in this order: a calibration of TP184 not yet run; an audit row that TP181-status found runnable, in the order of R42-TP181-class; then the description units of TP185, TP186 and TP188. Work listed as runnable beside an unarmed lane is reported as a fault with its hours. This rule is the analyst's standing one, not a ruling of the curator's.

Unchanged: nothing paid or remote; one scoring process at a time; sealed sets through the sealed runner; research packs stay private; the engine reads no sex, age or demographic column; tests use data already held.

## 3. Reader jobs

| Job | Lane | What | Size | When |
|---|---|---|---|---|
| Q91 | B | the three closed questions of TP189 on its 1,650 recalled events | 4,950 short answers; about half an hour at this lane's measured pace on short answers | first, after TP189-list-B and TP189-list-W are filed with equal values |
| G64 | W | the same, independently | about half an hour | when G58 ends (about Thursday 17 December midday by its measured pace), or at an earlier checkpoint (amendment IA) |
| Q92 | B | the one closed question of TP195 on the first request of each battle of the second draw, and of the 300 battles of the first draw's gate panel | 20,300 requests at about 12,000 an hour: about 1.7 hours | after Q91 |
| G65 | W | the same on the 600 gate requests this lane's host already holds: the first 300 battles of the second draw and the 300 of the first draw's gate panel | minutes | after G64 |

Carried: G59 (lane W's pass on the first 5,000 battles of the first draw) follows G65; Q85 and G60 stay fillers.

The prompt of Q91 and G64, given once for each event with the writer's text and nothing else. The reader is not told which feeling the event was written for:

> Here is a short account a person wrote of something that happened to them: [text]. Answer three things about the event as the writer tells it. A. Who or what mainly caused it? SELF: the writer's own doing. OTHER: another person or other people did it. NONE: no person did it (chance, illness, nature, circumstances). UNCLEAR: the text does not say. B. At the time the writer describes, could what went wrong still be put right, by the writer or by anyone? YES: the loss or harm could still be undone, made good or headed off. NO: it was done and could not be undone. NOLOSS: nothing went wrong and nothing was lost or under threat. UNCLEAR: the text does not say. C. Did the writer see it coming? YES: they expected it or had warning. NO: it came without warning. UNCLEAR: the text does not say. Reply with three words only, in the order A, B, C.

The prompt of Q92 and G65, given once for each battle with the person's first request and nothing else:

> Here is a request someone typed to an assistant: [request]. Could a careful assistant carry it out well without asking the person anything first? CLEAR: the request says what is wanted well enough to act on. UNCLEAR: something the assistant must know to do it well is missing, or the request can be read in two or more ways, so that asking first would be reasonable. Reply with one word only.

A text or request over a reader's byte budget is not cut: it is counted as over budget and reported by length quarter, as R42-TP181-G63-coverage did.

## 4. Cards

Every unit files `docs/exchange/r48/R42-<unit>.md` with its limit sentence. Seeds are 0 unless a unit says otherwise. A calibration unit writes its table to its own path (`PF_OUT`); no table in a bundle is written over. A margin belongs to the call it was calibrated with. When a calibration finds no size in four worlds of five, two cases. On the cards calibrated from the bundle (TP184, TP185, TP186, TP189) the registered unit still runs and can return met or could not say; it cannot return missed, and the report says so. On the cards whose made set this agent builds to a recipe (TP187, TP188, TP190, TP191) no word is read from real data, as each card says. Halves are the repository's own: writers or respondents sorted by the sha256 of `R42:half:` with their key, the first half of the list against the rest.

**TP183-qualify runs first on each host,** beside the binding units: `python3 tools44/replay.py --selftests` and then `python3 tools44/replay.py --all` from the unpacked bundle. The replay prints one line a table: identical, within one run, differs, or failed. A failed selftest or a failed table stops the units that use that file until it runs. `python3 tools44/calls_en.py` then runs every call printed in this packet on small made data, as a check of argument names.

### TP184. The adds, re-read (U4.1). First in the queue

- **Claim.** The results thread's reading of 12 December, unchanged: beside length and a reader's pleasantness, an add of .02 to .04 can come from nothing. R42-TP173-reread could call none of the eight adds: three returned could not say against their margins (forum .046, support .049, stories .029) and five had no margin.
- **Why five had no margin.** The made world in the bundle of 12 December stopped when a measured weight was below zero, and the wrapper saw that and never ran it. The sign of a weight carries nothing in that world: only its size does. The repaired `pf_adds.py` uses the size. Run for this bundle at 1,000 writers with both weights given below zero, its table has `m_adds` 0.054 and a smallest planted add recovered of 0.111, and every row equals the row of the table of 12 December. The fault was the analyst's (amendment IC).
- **Data.** No text is read again. The eight units of R42-TP160 and the adds printed in R42-TP163's units, as TP173 listed them.
- **Ask.**
  - *TP184-bind*: for each of the eight sources and for the worry narratives at 1,152 writers, `PF_N`, `PF_REL`, and `PF_BV` and `PF_BL` by the rule of amendment IC (root mean square over a source's scores, either sign), beside the values TP173-bind passed. A source with one score, or whose two sizes are unchanged to three decimals, keeps its calibration of 12 December.
  - *TP184-cal-<source>*, up to nine: `pf_adds.py` with those four settings and `PF_OUT` set to the unit's own path, nothing else changed (the script's own 100 data sets in each cell with nothing planted and 20 in each planted cell).
  - *TP184-reread*: every printed add against its source's `m_adds`: "adds" where `op_lead.verdict(result, "adds")` was met and the estimate is at least `m_adds`; "could not say" otherwise. The three panels side by side where a unit prints them. The eight headline adds are the eight rows of R42-TP173-reread; the adds of R42-TP163's units are read the same way and listed apart. Then the count that amendment HZ's display rule reads, over the eight, with each source's margin beside it and never as the result.
- **Reading.** An add under its margin returns as could not say. An add above it is a statement about that source only. By the handoff's own rule this card has those two outcomes: no add is called missed, since a margin from a made world rules out no size.
- **Limit.** One score a world: a source read as the mean over several scores has a narrower spread, so the margin is on the safe side for it. Two readers who share a blind spot agree too well; the grid's upper step is the allowance for that.
- **Print.** No search was made; a margin for an add beside an unreliable covariate is standard measurement-error reasoning and is not called new.
- **Units.** TP184-bind, up to nine TP184-cal-<source>, TP184-reread.

### TP185. Three feelings inside one person (U2.2)

- **Claim.** On record between writers (R42-TP174-pairs): another person responsible sets anger apart, and an event she did not predict sets fear apart. The record is narrower on the second: her rating of having predicted the consequences sets fear apart from anger (minus .179, met), and against sadness it could not say (minus .110, interval minus .226 to .003). The curator's words of 14 December, as the handoff quotes him: "Fear is something big and unexpected looming."
- **Data.** The second source of recalled events (R42-TP175-bind): 7,666 reports from 1,096 respondents, 1,091 with all seven feelings. The frozen projection keeps her answers on pleasantness, expectation, intensity and cause. The coping answer is among twenty further fields of the raw file and is not in the projection; its codes, and the names of the seven feeling codes, are not on record.
- **Why `op_pairs`.** The answers are yes-or-no or three steps, and every respondent has all seven feelings. So each contrast is read inside the person, in log odds, with nothing assumed about floors (standing ask 19).
- **Ask.**
  - *TP185-bind*: (1) The name of each feeling code 1 to 7, quoted from a file of the provider's that is held, with the file's name. If no held file names them, the unit binds them from the reports and says so: for each code, the share of its reports that contain each of seven feeling words with their close forms (joy or happy; fear or afraid; anger or angry; sad; disgust; shame or ashamed; guilt or guilty). A code takes a name only where that word's share on the code is at least twice any other word's there and is that word's highest share over the codes, and the one code whose reports she mostly answers as pleasant must come out as joy. The analyst recalls from memory, and from no file, that the source's own report counts joy 1,094, fear 1,095, anger 1,096, sadness 1,096, disgust 1,096, shame 1,096 and guilt 1,093, which is the order of the counts bound for codes 1 to 7; the unit prints that beside its table as a second check and not as a source. A code that takes no name stops the units that need it. (2) The coping answer brought from the raw file into the research projection: reports at each code, overall and by feeling. (3) The wording of the coping question and of each of its options, and the wording of the intensity question with the label of each end, quoted from the provider's own questionnaire or codebook as held, with the file's name. If the provider's text is not held, the unit says so, the coping contrasts are not run, and the lookup goes to the data collection thread (section 5). (4) The share of valid reports whose cause is a close person or another person, the three shares of the expectation answer, and the share of reports with no valid answer to each.
  - *The call*, the same in every unit, with `X` six indicator columns named by feeling and sadness as the reference:

    ```
    r = op_pairs.run(y, X, respondent, x_names=NAMES, contrasts={"anger_minus_fear": {"anger": 1, "fear": -1}},
                     n_shuffle=200, seed=0, linear=False)
    ```

  - *TP185-cal-cause*, *TP185-cal-expect*: `pf_labels.py` with `PF_NW` = respondents, `PF_SHARE` = the yes share of the cause answer, `PF_CUM3` = the shares of valid expectation answers at or below its first and at or below its second step, `PF_MISS` = the share of reports with no valid answer to the question in hand, `PF_OUT` = the unit's own path. Its lines for form `two` give `m_label` and the smallest difference found (`s_label`) for a yes-or-no answer, and its lines for form `three` the same for a three-step answer. The lines marked as the contrast give `m_contrast` and `s_contrast`, the margin and the smallest size for a difference of two feelings.
  - *TP185-cause*: `y` = 1 where her answer on cause is a close person or another person, 0 where it is herself or no person, missing where she gave none. Registered: anger above sadness, `op_pairs.verdict(r, "anger", "above", m=m_label, s_min=s_label)`; anger above fear, `op_pairs.verdict(r, "anger_minus_fear", "above", m=m_contrast, s_min=s_contrast, which="contrast")`. By rule 7 the report words this as what goes with anger.
  - *TP185-expect*: `y` = her expectation answer (1 not expected, 2, 3 expected, as `scripts/cb_isear_tables.py` reads the codes). Registered: fear below anger, `op_pairs.verdict(r, "anger_minus_fear", "above", m=m_contrast, s_min=s_contrast, which="contrast")` with the contrast's margins of form `three`.
  - *TP185-cal-coping*, *TP185-coping*, only if the wording binds: `y` = 1 where her coping answer is the option whose wording is being powerless, else 0. Registered, the handoff's "sadness highest" read over this card's three feelings: sadness above anger, `op_pairs.verdict(r, "anger", "below", m=m_label, s_min=s_label)`, and sadness above fear, `op_pairs.verdict(r, "fear", "below", m=m_label, s_min=s_label)`. As a description, by rule 4: fear against anger on every option. As a description taken from the review, which the handoff does not register: anger against sadness and against fear on the option whose wording is being able to act on the event.
  - *TP185-coping-table*, a description that needs no wording: reports at each coping code by feeling. The joy reports show which code means that nothing needed doing; no other code is named from counts.
  - *TP185-table-<answer>*, five units, descriptions for the channel table: every pair of the seven feelings on another person as the cause, herself as the cause, expectation, intensity and pleasantness. Shame against guilt and disgust against anger, which the handoff asks for, are among the pairs. For intensity the direction is as TP185-bind finds it; if the provider's text is not held, that table is printed with the codes as stored and no direction is named.
  - *TP185-halves*: the registered contrasts in the two halves of respondents.
  - *TP185-first-<rating>*, three units, descriptions added by the analyst: on the first source, where 1,186 writers gave two or more events, the call inside a writer on her anger, fear and sadness events, with `X` indicators of anger and of fear (sadness the reference) and `y` her own rating of another person's responsibility (`other_responsblt`), of her own control (`self_control`) and of having predicted the consequences (`predict_conseq`). Each prints the writers who give a usable pair. No word: no made world was run at that count, and few writers were dealt two of these three feelings.
  - *TP185-replay*, an independent check of the new operator on real data: the fit of *TP185-cause* again as a plain logistic regression with no intercept and no penalty (scikit-learn: `penalty=None`, `fit_intercept=False`, `tol=1e-10`, `max_iter=1000`). Every pair of one respondent's reports that differ on `y` enters twice: the row of `X` for the higher answer less the row for the lower, with label 1, and the same difference with its sign turned, with label 0. Each of the two carries the weight the operator gives the pair: the number of steps between the two answers (1 for a yes-or-no answer) over the respondent's valid reports less one. The six coefficients should agree with the operator's to three decimals; the unit prints both.
- **Made world** (`pf_labels.py`: 1,096 respondents with seven reports, 20 worlds a cell, a yes-or-no answer and a three-step answer made from each world).
  - With nothing planted (plain; a wider spread of persons; 13 per cent of answers missing), a feeling against the reference had its interval above zero in at most 1 of 20 worlds of any cell for the yes-or-no answer and 2 of 20 for the three-step answer. Margins `m_label`: 0.202 and 0.213 log odds. The difference of two feelings, which is the form of the contrast `anger_minus_fear`, had its interval above zero in at most 2 of 20 and 1 of 20; margins `m_contrast`: 0.224 and 0.173.
  - The smallest planted difference met at the margin in at least four worlds of five was 0.3 log odds for the yes-or-no answer and 0.5 for the three-step answer. A difference of 0.2 had its interval above zero in 10 of 20 and 13 of 20 worlds. For the contrast the smallest sizes were 0.5 and 0.3. With 20 worlds a cell these sizes are coarse: one world either way moves a size by a step of the grid (0.1, 0.2, 0.3, 0.5). The bundle's table has the three-step answer with shares of 0.52 and 0.83 at or below its first and its second step; the calibration units set the source's own.
- **Reading.** Each registered contrast on its own: met; missed, where the whole interval lies under the smallest size found and reaches zero; could not say. A contrast clearly on the other side of zero is reported as a result against.
- **What the review said of the coping answer, and what was done.** It is right that the answer is a set of options and not a scale, and no unit here reads it as a number. The list of codes it gives could not be confirmed: the one related questionnaire wording the analyst found, which is not this source's and carries no numbers, lists the options in the reverse order, and no codebook is held. So the codes are bound from the provider's own text or not used. Its two lines headed "Registered" are a second model's and are not the handoff's.
- **Limit.** One event a feeling, recalled on request for a named feeling. Every answer was given after the feeling. The contrasts say what her account of an anger event has that her account of a sadness event lacks.
- **Print.** Scherer and Wallbott (1994) is cited from the analyst's memory as the source's own report; it was not looked up, and no codebook was seen. Not called new.
- **Units.** TP185-bind, TP185-cal-cause, TP185-cal-expect, TP185-cause, TP185-expect, TP185-coping-table, five TP185-table-<answer>, TP185-halves, three TP185-first-<rating>, TP185-replay start today. TP185-cal-coping and TP185-coping exist only if the wording binds.

### TP186. Which need was hit (U2.3)

- **Claim.** The curator's worry of 14 December, as the handoff quotes him: "I worry that with rage, fear and sadness we're conforming to other theories rather than making other theories conform to us." The theory's own claim is that which need the change was in is part of what picks the channel. The appraisal accounts in print pick the feeling from features of the event and name no need.
- **Data.** (a) The 6,600 recalled events of 2,379 writers, with her 22 ratings, both readers' pleasantness, seventeen need tags and ten channel readings (R42-TP161-writer); 1,200 of the same release's events were also rated on the 22 scales by five onlookers each (R42-TP176-bind). (b) The second source (R42-TP175-bind), seventeen need tags saved for every report.
- **Part (a): what the made world did to the handoff's form.** The handoff asks whether the need tags improve the held-out forecast of which of thirteen feelings she was recalling, beyond her own ratings, length and a reader's pleasantness, above the band of rotated heads (step `need_after_plain`). In `pf_kinds.py`, at 6,600 events, tags with no need content that read her appraisals from the text more cleanly than her own single ratings give them passed that rule in 20 of 20 worlds, and in 20 of 20 where her ratings were noisier. With the ten channel readings held before the tags are added (step `need_after_all`, the analyst's stricter step) they still passed in 17 of 20 and 19 of 20. Tags built from her ratings alone passed in 0 of 20 worlds at the first step and 0 of 20 at the second. The margin that cleaner reading sets was 0.021 at the handoff's step and 0.014 at the stricter one, and at both only a need content of size 1.2, half again as large as what separates the feelings on her appraisals, was found beyond it in four worlds of five. So the full-size run is a description. The test is a second design: the 1,200 events with the onlookers' mean ratings in the base, a second measure of the same appraisals whose noise is not hers. Three things in it are the analyst's and not the handoff's, and the delivery note lists them: the onlookers in the base; the ten channel readings held before the need tags are added (step `need_after_all`), so that a gain is need content beyond the channels; and no reading in halves of the writers, which the handoff asks for and 1,200 events cannot carry. The full-size run keeps the handoff's form (step `need_after_plain`) and its halves beside the stricter step.
- **Ask, part (a).**
  - *TP186-bind*: events of each of the thirteen feelings; whether each of the 1,200 onlooker events can be matched to its row among the 6,600 by the release's own id, which is the gate of the second design; for each of the 22 ratings, the link between two random halves of an event's onlookers and between her rating and the onlookers' mean. From those, the unit states the share of one onlooker's rating that is shared (`PF_OREL`) and of her own (`PF_RREL`), as medians over the ratings. It also lists whether the rotated sets of need tags behind the rotated-head band of R42-TP161-writer are saved, or can be computed again from the saved vectors: they are `ROT` in the call. If neither, the calls run without `rot`, each gain is printed with no band, and no word is given.
  - *The call*, with `Y` thirteen 0/1 columns, one a feeling:

    ```
    blocks = {"ratings": her 22, "readers": onlookers' mean of the 22, "plain": [log words, pleasantness], "channel": 10, "need": 17}
    full:  op_blocks.run(Y, blocks_without_readers, writer, ["ratings", "plain"],
                         [("need_after_plain", [], ["need"]), ("need_after_all", ["channel"], ["need"])],
                         rot={"need": ROT}, n_folds=5, B=2000, n_shuffle=200, seed=0)
    ON:    op_blocks.run(Y, blocks, writer, ["ratings", "readers", "plain"], [("need_after_all", ["channel"], ["need"])],
                         rot={"need": ROT}, n_folds=5, B=2000, n_shuffle=200, seed=0)
    v = op_blocks.verdict(r, "adds", m=m_kind, step="need_after_all", group="all")    # the word is v["verdict"]; print v["reason"]
    ```

  - *TP186-cal-full*, *TP186-cal-on*: `pf_kinds.py` with `PF_NW`, `PF_NE` (and `PF_NW2`, `PF_NE2`) at the bound counts, `PF_RREL` and `PF_OREL` as bound, `PF_OUT` = the unit's own path. Its footers give `m_kind` for each design.
  - *TP186-full*, *TP186-full-halves*, descriptions: the full call on the 6,600 events and in each half of writers. The report prints each gain, its band and its interval beside `m_kind`, and says in words: a gain under `m_kind` shows nothing beyond a cleaner reading of what she rated.
  - *TP186-on*, the registered unit, only if the events match: the ON call on the 1,200 events.
  - *TP186-second*, a description: the full call on the second source, with `Y` its seven feelings and the base her four answers and the plain features. With four answers in the base the trap is at its widest, so no word is given.
- **Made world, second design** (1,200 events, five onlookers).
  - With no need content the rule was met in none of the 20 worlds of each of three cells (nothing; cleaner reading; cleaner reading with noisier ratings of hers), and the margin `m_kind` came out at about zero (minus 0.0003), so in this design the rule's own band and interval do the work. At this size, without the onlookers in the base, cleaner reading passed in 2 of 20: at 1,200 events the trap is mostly quiet for want of events, and the onlookers take away what is left of it.
  - A need content of size 0.8, as large as what separates the feelings on her appraisals, was met in 20 of 20; of size 0.5, in 13 of 20; of size 0.3, in 1 of 20. So this design finds only need content about as strong as the appraisals themselves, and a could not say here says little about a weaker one.
  - The bundle's table was made with 10 rotated sets, 60 draws and 6 shuffles to fit the time; a calibration unit keeps those settings, and the real calls use the operator's own.
- **Part (b), inside a person on the second source.** Directions registered from the first source's printed profiles (the card on record is `TP23-profiles`): the tranquility and health tags on her fear report (the handoff says the safety tag; none of the nineteen saved tags has that name, and `tranquility` is the analyst's reading of it), food on disgust, power and order on anger, family on sadness, approval on shame.
  - *TP186-b-bind*: the seven tags as saved for each report, and the same column of each of the 200 rotated heads R42-TP175-event used. If those columns are not saved and cannot be computed again from saved vectors, the five units print each `d` with its interval, no band and no word.
  - *TP186-b-cal*: `pf_diff.py` with `PF_EVENTS` = "1096,1096" and `PF_OUT` = the unit's own path, for `m_d`. In the table of 12 December, at about 415 events a feeling, `m_d` was 0.137 and the smallest difference found 0.3 standard units. That made corpus pairs few writers; here every respondent gives both events, so the margin is on the safe side.
  - *TP186-b-<feeling>*, five units (fear, disgust, anger, sadness, shame). For each registered tag, with `z` the tag and its 200 rotated columns, each taken as the residual from a least-squares fit on indicators of her cause answer and her expectation answer over all reports, a missing answer being a level of its own: for each of the six other feelings `g`, `r = op_diff.run(z, feeling, f, g, respondent, B=2000, n_shuffle=200, seed=0, names=NAMES)` and `op_diff.verdict(r, "higher", col=tag, m=m_d)`. For each pair of feelings the band is the 95th percentile of the 200 rotated columns' signed `d`. `op_diff` reads the difference of the two feelings' means over their pooled spread, with whole respondents drawn; all reports of the two feelings enter, and at least 1,091 respondents give both.
  - *TP186-b-table*, a description: all nineteen tags by the seven feelings. *TP186-b-halves*: the registered tags in each half of respondents.
- **Reading.** (a), second design: met, missed or could not say by the operator's rule at `m_kind`. (b), each tag on its own: met when it is read higher on its registered feeling than on each of the six others and each `d` is above the rotated band; missed when the operator returns missed against at least one other feeling; could not say otherwise. No count across tags is a result.
- **Limit.** The tags are a reader's. A miss says this reader cannot see it. The onlookers rated what they read and not what she lived. In (b) the directions come from one earlier source and her two answers are held as coded.
- **Print.** No search was made; not called new.
- **Units.** TP186-bind, TP186-cal-full, TP186-full, TP186-full-halves, TP186-second, TP186-b-bind, TP186-b-cal, five TP186-b-<feeling>, TP186-b-table, TP186-b-halves start today. TP186-cal-on and TP186-on exist only if the events match.

### TP187. Paragons from the data held (U2.4(a) and (b))

- **Claim.** The curator's ask of 14 December, as the handoff quotes him: "Can we start trying to assemble the flawless Paragon situation out of each emotion, if that's what we're trying to identify?" and "can we do a search through our own existing data". His rule for what one is, from the same handoff: "Any emotional channel can't be reliant upon any other emotional channel to function". The method of corners is the Theory and Research thread's; the registered gradient is the results thread's reading of a corner.
- **Data.** The recalled events with her intensity and ratings (R42-TP174-bind, R42-TP161-writer); the 1,200 events five onlookers judged (R42-TP176-bind).
- **Not in the bundle.** The gradient's measure and made world are this agent's to build, and TP187-cal decides whether real data is read.
- **Ask.**
  - *TP187-bind*: whether the release's own table of onlooker answers carries the feeling each onlooker chose for the event. The columns bound so far are the 22 ratings, so the analyst expects part (a) to close here. If it does, *TP187-nearest*, a description from saved answers: by the feeling she was recalling, which feeling onlookers name when they miss; and her own ratings on the events all five named right against the events they split on (`op_diff` with those two groups as the labels). If it does not, part (a) closes at binding: the handoff asks for no new reading.
  - *TP187-build*, part one, the measure. Corners are fitted on other writers: with writers dealt to five folds, the corner of a feeling is the mean, over the training writers' events of that feeling, of her ratings standardised over all events, leaving out `intensity` and `goal_relevance`, which leaves twenty. The corners are computed once for each fold and are not fitted again inside the draws of writers. Distance is Euclidean over the twenty. For a held-out event of feeling f: `own` = minus its distance to the corner of f; `other` = minus its mean distance to the other corners; `matter` = her `goal_relevance`. Inside each feeling, the partial rank link of her `intensity` with `own`, holding `other` and `matter`, and of `intensity` with `other`, holding `own` and `matter`; each averaged over feelings by events, with whole writers drawn 2,000 times.
  - *TP187-build*, part two, a made set at the source's counts: (i) intensity follows how much it mattered and nothing else, with events nearer a corner mattering more; (ii) intensity follows how far the event is from the average event, whichever way, a cell the analyst adds to the handoff's one; (iii) intensity follows nearness to its own corner, at partial links of 0.1, 0.2 and 0.3.
  - *TP187-cal*: the registered reading (the link with `own` above zero and above the margin, and the estimate of the link with `other` under the margin) must pass in under a tenth of the sets of (i) and (ii), which is the handoff's own check, and the unit names the smallest size of (iii) found in 16 of 20.
  - *TP187-gradient*, *TP187-gradient-halves*: the real events and each half of writers, only if the calibration passes.
- **Reading.** Loses if her intensity follows nearness to other feelings' corners as much as to its own, or follows only how much the event mattered: the link with `own` lies under the smallest size found with its interval reaching zero. Met: above zero and above the margin, with the estimate of the link with `other` under the margin. Anything else is could not say.
- **Limit.** A corner is an average of ratings given after the event. The warning on record: suddenness raised anger and sadness alike (TP35-suddenness and its audit row).
- **Print.** Sonnemans and Frijda (1995, Cognition and Emotion 9, 483 to 506): the abstract says the concern variables show the highest correlations with felt intensity. That is the rival in the loss rule, how much it mattered. Only the abstract was seen.
- **Units.** TP187-bind, TP187-build and TP187-cal start today. TP187-nearest exists only if the column binds; TP187-gradient and TP187-gradient-halves only if the calibration passes.

### TP188. What ranks two events of one kind (U2.5)

- **Claim.** The audit's finding: a reader's pleasantness matches her own across kinds of event (.254) and not inside a kind (.003, interval minus .031 to .034; R42-TP181-TP44 and R42-TP181-TP44-within). Registered, the results thread's: inside a kind, that kind's own channel reading ranks how strongly she felt it, beyond length and above the rotated band: RAGE among anger events, FEAR among fear, the grief reading among sadness, and SHAME, PRIDE and DISGUST each among its own.
- **Data.** First source: her `intensity` and ten channel readings for 6,600 events. Second source: her intensity answer for 7,666 reports, with nine channel scores in the frozen panel and the tenth, the PRIDE head, run since for R42-TP175-event by that report's pins; five of the six kinds have a feeling there (no pride reports).
- **Not in the bundle.** The operator is `op_blocks`, as qualified. The made set at each kind's own count is this agent's to build.
- **Ask.**
  - *The call*, on the events of one kind, with `y` her intensity:

    ```
    r = op_blocks.run(y, {"plain": log_words, "own": that kind's reading, "others": the other nine}, writer, ["plain"],
                      [("own", [], ["own"]), ("others_after_own", ["own"], ["others"])],
                      rot={"own": ROT}, n_folds=5, B=2000, n_shuffle=200, seed=0)
    v = op_blocks.verdict(r, "adds", m=m_rank, step="own")    # the word is v["verdict"]; print v["reason"]
    ```

    `ROT` is 200 random rotations of that channel's head, read on the same saved vectors. On the second source the unit first states which end of the intensity answer is the strongest, from the provider's text that TP185-bind quotes; if that text is not held, the second source's units are descriptions with the direction unknown.
  - *TP188-build*, *TP188-cal-first*, *TP188-cal-second*: first a listing for each source: whether all ten readings are held, and whether the 200 rotated columns of each kind's head are saved or can be computed again from saved vectors. A kind with no rotated columns returns its gain with no band and no word. Then a made set at the count of events and writers of the smallest and of the largest kind on that source, intensity at her own shares of its steps, log words linked to intensity at the measured link, 20 sets a cell, 50 rotated columns. Cells: the reading is noise; the reading follows length only; the reading follows how plainly the text is of its kind, a column unrelated to intensity; the reading follows intensity at links of 0.1, 0.15, 0.2 and 0.3. `m_rank` is the largest 95th percentile of the gain over the cells with nothing about strength, and the unit names the smallest link met at the margin in 16 of 20. If a link of 0.3 is not found at a count, the kinds of that count return the table and no word.
  - *TP188-<kind>-first*, six units, and *TP188-<kind>-second*, five. Each prints the step `others_after_own` as a description: whether the other nine readings rank her intensity once the kind's own is in.
  - *TP188-halves-first*, *TP188-halves-second*: every kind in each half of writers.
  - *TP188-lattice-<feeling>*, seven units, descriptions: on the first source, for each of the seven feelings with no registered kind (boredom, guilt, joy, no-emotion, relief, surprise, trust), the gain of each of the ten readings in ranking her intensity beyond length, with its band. No words.
- **Reading.** Each kind on each source. Met: the whole sample meets the rule and the gain is above the band in both halves. The handoff's loss rule is: inside the band in both halves. Here it is read through the operator: missed when `op_blocks.verdict` returns missed in both halves (the gain is clear of zero and not above the band, or its interval's upper end is under `m_rank`); could not say where a half is undecided. The report prints, for the whole sample and for each half, the gain, its band, its interval and the operator's word with its reason, so the handoff's rule can be read as written. By amendment HZ nothing changes on the display unless TP187 fails too.
- **Limit.** Intensity is one answer given after the event. A reading can rank it by reading how much she wrote about it; length is held, and what else rides on length is not.
- **Print.** As TP187.
- **Units.** TP188-build, two TP188-cal, six TP188-<kind>-first, five TP188-<kind>-second, two TP188-halves, seven TP188-lattice-<feeling>.

### TP189. Can it still be put right? (U2.6)

- **Claim.** The curator's sketch of 12 December, as the handoff quotes him: "Rage is a prediction of a loss that. and then also a prediction of the ability for it to raise, to rise back up." The Theory and Research thread's direction, for the record: whether a loss can be undone separates RAGE from SADNESS more than who did it. On record: who did it separates them by .98 and her own control by .30 (R42-TP174-pairs). No held source asks it outright.
- **Data.** The 1,650 recalled anger, sadness and fear events of R42-TP174-bind (550 each), with her 22 ratings. Reader jobs Q91 and G64 (section 3).
- **Ask.**
  - *TP189-bind*: the release's own wording of the three ratings the gate uses (another person's responsibility, her own responsibility, having predicted the event), with the label of each end, and the share of the 1,650 events at each step of each. If the release carries no wording for the first, the end that means another person was responsible is taken as the end on which her anger events lie above her sadness events (R42-TP174-pairs has that difference at plus .98), and the report says the gate's direction was set that way. The other two ratings feed descriptions only; without wording they are printed against the marks at both ends and no direction is named.
  - *TP189-list-B*, *TP189-list-W*: the blind roster of the 1,650 texts, built by the same rule on each host so that nothing is copied between them (amendment IB): the events of R42-TP174-bind ordered by the sha256 of the event id (the id as its UTF-8 text), ids only beside each text. Each unit prints the sha256 of its ordered ids joined by newlines, and the two printed values must be equal before either reader starts.
  - *TP189-cal*: `pf_diff.py` with `PF_EVENTS` = "550,550" and `PF_OUT` = the unit's own path, for `m_d` and `m_pair`.
  - For each reader, on its own host, with columns `put_right` (1 for YES, 0 for NO, missing for NOLOSS or UNCLEAR), `other` (1 for OTHER, 0 for SELF or NONE, missing for UNCLEAR) and `saw` (1 for YES, 0 for NO, missing for UNCLEAR):
  - *TP189-gate-<reader>* (standing ask 21): the reader marked at least 30 events OTHER, the count R42-TP162-gate asked of each reader, and at least 30 not, which the analyst adds; and the agreement (kappa) of its OTHER mark with her own rating of another person's responsibility, taken as a yes at the two steps nearest the end that TP189-bind finds to mean another person was responsible, is at least .60, the floor R42-TP162-gate used. The gate and its floor are the handoff's; that cut of her rating is the analyst's, and the unit prints the kappa at the cut on either side of it too. The unit prints the kappa, the same with the reader's marks dealt again across events 200 times, and as descriptions the SELF mark against her rating of her own responsibility and the `saw` mark against her rating of having predicted the event. A reader that fails is not read. If both fail the card closes, as the handoff rules.
  - *TP189-test-<reader>*: `r = op_diff.run(z, feeling, "anger", "sadness", writer, pairs=[("put_right", "other")], B=2000, n_shuffle=200, seed=0, names=["put_right", "other", "saw"])`. Registered, his: `op_diff.verdict(r, "higher", col="put_right", m=m_d)`. Registered, the other thread's: `op_diff.verdict(r, "separates_better", pair=("put_right", "other"), m=m_pair)`. As descriptions: the same three columns for anger against fear and for sadness against fear. The operator's own shuffles deal the feelings again inside each writer who gave two or more of these events. Beside them the unit prints the handoff's null: the reader's marks dealt again across the 1,100 events 200 times, and where the real `d` of `put_right` sits among those.
  - *TP189-adds-<reader>*, a description: on the 1,100 anger and sadness events, what the three marks add to telling the two apart beyond her 22 ratings and the plain features (`op_blocks`, the gain with its interval; marks are not a head, so there is no band and no word).
  - *TP189-rule7*, a description for rule 7, for each reader that passed its gate: the share of anger events it marks NONE, and her own rating of another person's responsibility on those events beside the sadness events marked NONE. It says whether a someone is needed for anger. It cannot tell a trigger from an effect.
  - *TP189-agree*, which waits (transfer T8, section 5): with both readers' coded answers on one host, their agreement on each mark, and the share of anger events both mark NONE.
- **Reading.** Each registered line: met when it is met on every reader that passed its gate; missed when it is missed on every such reader; could not say otherwise, and the report says when one reader carried it alone. Loses, his: no higher in anger than in sadness, beyond margin. Loses, the other thread's: it separates the pair less than who caused it.
- **Limit.** A mark is what a reader takes from her telling, after the fact. An event told as beyond repair may have felt open when it happened.
- **Print.** No search was made; not called new.
- **Units.** TP189-bind, TP189-list-B, TP189-list-W and TP189-cal start today. Behind the reader jobs: two TP189-gate, two TP189-test, two TP189-adds, TP189-rule7. TP189-agree waits on the curator.

### TP190. The share test (U4.3)

- **Claim.** The Theory and Research thread's, from its note of 13 December: the meter's lead on an outcome about one need grows with that need's share of pleasantness in the source.
- **Data.** Scores and readings already saved on the hosts for the units of R42-TP160, R42-TP163 and R42-TP171. No reading pass.
- **Not in the bundle.** This agent builds the measure and its made set.
- **Ask.**
  - *TP190-bind*: every scored outcome of those units that reader B's label of R42-TP177 marks SINGLE (its option reads "about one particular need or thing in her life"), with its source and writers; and for each, the need tag it is about, set by this unit from the item's wording alone before any lead is read, and printed as a table. One reader's labels are used because the paired labels wait on a copy (R42-TP177-agree); the report says so. The unit runs on the host that holds reader B's labels and pleasantness, lists any saved score of those units it does not find there, and copies nothing (amendment IB).
  - *TP190-build*: in each source, reader B's pleasantness of a writer's texts fitted on her seventeen mean tags, five folds of writers; `share` of a tag = the fall in held-out skill when that tag is left out, not below zero, divided by the sum over tags. The meter's `lead` on an outcome = the skill of the plain features less the skill of the reading, as that unit printed them. The statistic is the rank link, across all bound outcomes, of `lead` with the `share` of the outcome's need; its null deals the need labels again among the outcomes of each source, 2,000 times, and its interval comes from 2,000 draws of outcomes with replacement inside each source. A made set at the bound count of outcomes and sources: leads that are noise at the printed intervals' width; leads that follow the share at rank links of 0.2, 0.4 and 0.6.
  - *TP190-cal*: the rule must pass in under a tenth of the noise sets, and the unit names the smallest link found in 16 of 20. With fewer than twelve bound outcomes, or no link found, the card closes with the table.
  - *TP190-share*: the real outcomes, only if the calibration passes.
- **Reading.** Met: the link is above the 95th percentile of the 2,000 dealt links and at least the margin. Loses, the handoff's rule, if the lead does not follow the share under the shuffle: the link is at or under that percentile and its interval lies under the smallest link found. Anything else is could not say.
- **Limit.** The outcomes come from a list of sixty questions in eight source instruments (R42-TP177-list), and only those marked SINGLE enter; the unit prints how many. The need of an outcome is set from its wording by this unit, and one reader's labels pick the outcomes.
- **Print.** No search was made; not called new.
- **Units.** TP190-bind, TP190-build and TP190-cal start today. TP190-share exists only if the calibration passes.

### TP191. Match on pleasantness, do not regress it out (U4.2)

- **Claim, and what the record shows.** The handoff says an older green "turned over once a reader's pleasantness was regressed out" and cites R42-TP181-TP55 (minus .739, interval minus .873 to minus .578, "where a positive difference was registered"). Read first-hand, the record says something else. The original card (`docs/exchange/result-sheets/TP55.md`, "Anxiety as a loss ahead") registered a positive difference for likeness to sadness less likeness to fear, and missed it in the opposite direction: minus 1.011 (interval minus 1.092 to minus 0.877), the anxious texts' profile linked plus .432 with the fear texts and minus .580 with the sadness texts. The green on the map stood for that reversed finding: texts about feeling anxious read like the fear texts and unlike the sadness texts. The audit row held length and pleasantness and got minus .739: the same sign and about 73 per cent of the size, with the link to fear at .353 (interval .240 to .459) and to sadness at minus .386 (interval minus .469 to minus .279). Its words "opposite the positive prediction" restate the original miss of the registered direction. So the finding the green stood for did not turn over: it shrank by about a quarter and stayed clear of zero. Whether the mark goes back is the results thread's and the curator's to say; this card rules on no mark, and the delivery note reports the reading to the curator.
- **What is left to test.** The handoff's question of method stands: is an adjusted result better made by matching than by regression? A match is also a second check on the finding, since a regression on signed pleasantness can take out part of what anxious and fearful texts share, which is the results thread's guess.
- **Data.** TP55's source: 24,850 situations from 810 writers, with reader W's pleasantness and the nineteen tags saved.
- **Not in the bundle.** This agent builds the matching and its made set.
- **Ask.**
  - *TP191-bind*: the original contrast as R42-TP181-TP55 computed it, with its sign convention in one sentence, and the count of texts in the three groups it compares.
  - *TP191-build*: texts are sorted into cells by tenths of log word count and tenths of the reader's pleasantness. A cell that lacks any of the three groups is dropped, and inside a kept cell each group is weighted to the same total, so the three groups have the same spread over cells. The original contrast is recomputed on the weighted texts, with whole writers drawn 2,000 times and the matching redone in each draw. The unit prints the share of each group's texts kept. A made set at the source's counts: tags that carry pleasantness and length and nothing else, in groups that differ on both; and the same with anxious texts sharing a planted direction with fear texts at three sizes.
  - *TP191-cal*: the matched contrast must be read on the registered side in under a tenth of the sets with nothing planted, and the unit names the smallest planted size found in 16 of 20 and the margin.
  - *TP191-match*: the real texts, only if the calibration passes. Registered, in the record's convention: likeness to sadness less likeness to fear is below zero under matching. That is the handoff's direction in its own words: texts about feeling anxious read nearer the fear texts than the sadness texts. It is the reverse of the direction the original card registered, and it was chosen after the original result was seen on these same texts, which is why a result here is provisional (Limit).
- **Reading.** Met: the matched difference's interval lies below zero and beyond the margin. Missed: the interval reaches zero or lies above it, with the smallest size found ruled out; the handoff words this as "the matched contrast is at or below zero, beyond margin", its contrast being the same difference with the sign turned. A match that keeps under half of a group's texts returns could not say, and so does anything else. The report prints the audit row's regression-adjusted figure beside the matched one: whether the two methods agree is the answer to the handoff's question of method.
- **Limit.** The handoff's, kept: the engine's own word on this row is that it needs a new, independently rated source, and a match on the same source is provisional either way. The original card's own: the words were assigned, and apprehensive and afraid are close in meaning.
- **Print.** Coarsened matching is a standard method (Iacus, King and Porro 2012, Political Analysis 20, 1 to 24); cited from memory, not looked up.
- **Units.** TP191-bind, TP191-build and TP191-cal start today. TP191-match exists only if the calibration passes.

### TP192. A second instrument for the finished mark (U4.6)

- **Claim.** From a published page, as the handoff quotes it without saying whose: "It's training models based upon quick System-1 approval clicks". On record: the finished mark won on two draws with one reader (R42-TP162-fit-20000, R42-TP179-fit), and the second reader's small panel lost the longer answer in every one-sided pair to its byte budget (R42-TP181-G63-coverage).
- **Ask.**
  - *TP192-bind*: which reader families are installed on each host today. Every script on record names one family. The unit lists; it installs nothing.
  - The rest waits on a second family being installed locally, which is the curator's line (section 5). When it opens: 400 battles drawn from the second draw by hash; each answer given whole where it fits the budget, and otherwise as its first 1,500 and last 4,500 bytes with the cut marked, since whether an answer finishes shows at its end; the gate of R42-TP162-gate against reader B's marks on the same sides (kappa at least .60, at least 30 positive marks from each), with coverage of at least 95 per cent in every length quarter; then the registered comparison refitted on the second reader's marks.
- **Reading.** Loses if the gate fails, or the finished side's log odds on the second reader's marks do not clear the registered margin of .187. By amendment HY the three outcomes are: met when the interval lies above zero and the estimate is at least .187; missed when the interval's upper end is under .187; could not say between. A failed gate closes the card with no reading of the marks.
- **Limit.** The handoff's, kept: no person has labelled these answers. Two readers agreeing is not people agreeing.
- **Units.** TP192-bind starts today.

### TP193. The person at the engine's grain, and two bindings (U4.5, U1.4(a))

- **Ask.** Three binding units, each a listing with counts and no test.
  - *TP193-dated* (U4.5): does any held text source have twenty or more dated texts by one writer with her own rating beside each? The record says none is bound: the worry narratives have three waves, the chat situations an assigned word and no date, and the diary study's texts were never exported (337 ids across 8 files, 0 texts). The unit re-reads that study's files for texts and ratings a person, and says what would have to be reconciled.
  - *TP193-blogfields*, taken from the review: the names of the fields the held copy of the blog corpus carries for each post, and whether any is a mood or a rating the writer set herself. The record names none. Field names only; no demographic column is read.
  - *TP193-traits* (U1.4(a)): the curator's question of 14 December, as the handoff quotes him: "Does openness directly predict the line?" Does a held source carry a trait form beside events that can be split by where the feedback came from, the task itself or another person's praise, with her own rating of her competence after? The two to check are the need-support episodes (R41-TP143-contrasts) and the recalled events, where five traits are held for all 2,379 writers. If one binds, the unit says which fields carry the split. The registered contrast is written only after that, as the handoff rules.
  - *TP193-drift*, a description that opens when Q85 has read the 852 priority writers of the blog corpus: for each writer with forty or more openings, the link of each need tag with the reader's pleasantness in her early and her late half, and how well her departures from the common links repeat between halves against between alternating openings. It mirrors the diary's drift in text. The pleasantness is a reader's and not hers, so it says nothing of U4.5.
- **Reading.** None. If TP193-dated and TP193-traits find nothing, both needs go to the data collection thread.
- **Units.** TP193-dated, TP193-blogfields and TP193-traits start today. TP193-drift waits on this agent's own reader job.

### TP194. The forecast with this wave held (taken from the review)

- **What.** R42-TP178-waves read the engine's lead on worry at the same wave (.176) and at the next (.120) and found it fell. The review argues that a fall of a lead is the wrong question, and asks for a forecast of the next wave with this wave held. That arm was run under TP178: with her current worry score in the baseline, the later lead was minus .597. Its interval was withdrawn on 14 December because one of 2,000 draws had an undefined correction factor.
- **Ask.** *TP194-arm*: that arm's interval again, with the rule stated first: a draw whose correction factor is undefined is counted and left out, and the interval is given only if fewer than one draw in a hundred is. *TP194-raw*: the same arm with no correction for reader disagreement, the two held-out skills and their difference with an interval.
- **Reading.** None is registered here; the arm was registered under TP178. The report says in one sentence whether, with this wave's own score known, the reading adds to the forecast of the next.
- **Units.** TP194-arm, TP194-raw.

### TP195. Votes where the request was unclear (taken from the review)

- **Claim.** The review's, taken up by the analyst as a companion to TP192; it is not the curator's and not the handoff's. Preference votes go against an answer that asks back even where the request was unclear enough for asking to be reasonable.
- **Data.** The second draw of 20,000 battles, with reader B's `finished` and `asks_back` marks on its answer sides (Q90: 36,204 of 40,000 sides carry the second mark). The first draw has `asks_back` marks only on the 300 battles of its gate panel, so it gives the gate its requests and no battles to the fit. Reader jobs Q92 and G65 (section 3).
- **Ask.**
  - *TP195-list*: in the second draw, the battles where one side asks back and does not finish and the other finishes and does not ask back (294 by R42-TP179-back), with the vote.
  - *TP195-gate*, which waits (transfer T9, section 5): on the 600 gate requests, the agreement of the two readers on UNCLEAR by the rule of R42-TP162-gate: kappa at least .60 and at least 30 UNCLEAR from each.
  - *TP195-cal*, after Q92: for the count of listed battles whose request is UNCLEAR, the largest share of wins for the asking side whose 95 per cent interval still lies under one half. No made world is needed for one share against one half.
  - *TP195-fit*, only if the gate passes: among listed battles with an UNCLEAR request and a winner, the share won by the side that asks back, with its interval. Registered, the analyst's: under one half. As a description: that share beside the same share on CLEAR requests, and their difference.
- **Reading.** Met, in the analyst's registered direction: the interval of the asking side's share lies under one half. A result against: the interval lies above one half. Anything else is could not say, and the report prints the calibration's figure so that the size it could have found is on the page. If it could not say for want of battles, the next step would be the `asks_back` mark on the first draw, some hours of lane B; this packet does not ask for it.
- **Limit.** Clarity is two models' judgement of the request, not what the person meant. The voters saw both answers; nothing here says what a person asked back would have done next.
- **Units.** TP195-list starts today. TP195-cal waits on Q92; TP195-gate and TP195-fit wait on the curator's line.

### TP181, continued, and the fourth filler

- **The audit (the handoff's filler 2).** Seventeen of its rows have no sheet, and one of them was running at the read. The repository's state file (`docs/exchange/r42/TOPUP_UNIT_STATE.md`) says of the rest: "Some rows require missing appraisals or a matched word-level outcome. Six blog rows need coverage from G60 or Q85. The first fifteen eligible decisions have not been reached." So none of the seventeen is counted here as work that can start today. *TP181-status*, one unit in the first block: for each row of R42-TP181-class that has no sheet when the unit runs (seventeen at the read), what it waits on and who owns that. A row it finds runnable joins the dry list of amendment ID, in the order of R42-TP181-class.
- **Simulated writers, corrected histories (the handoff's filler 4).** *TP196-bind*: what the history arms of G3-S14-MAKER-1 need, and whether the corrected selection labels are held. The arms on a local reader run behind every job of section 3. The arm with a frontier model is a paid or remote call, which the standing rules bar; it waits on the curator's word (section 5).

## 5. Opens when

**Behind this agent's own reader jobs, bindings or calibrations** (18 units, counted apart from the units that can start today):

| Units | Wait on |
|---|---|
| TP185-cal-coping, TP185-coping | TP185-bind quoting the provider's wording of the coping question and its options |
| TP186-cal-on, TP186-on | TP186-bind matching the 1,200 onlooker events to their rows |
| TP187-nearest | TP187-bind finding the onlookers' chosen feeling |
| TP187-gradient, TP187-gradient-halves | TP187-cal passing |
| Two TP189-gate, two TP189-test, two TP189-adds, TP189-rule7 | Q91 on lane B (tonight) and G64 on lane W (when G58 ends, about Thursday midday) |
| TP190-share, TP191-match | their calibrations passing |
| TP193-drift | Q85 having read the 852 priority writers |
| TP195-cal | Q92 |

**Waiting on someone else** (counted as zero hours):

| Line | Waits on | Owner |
|---|---|---|
| TP189-agree: the two readers' agreement on the three marks | transfer T8: reader W's 1,650 coded answers (ids and three words, no text) to the host that holds reader B's, or the other way | the curator's line |
| TP195-gate and TP195-fit | transfer T9: one reader's 600 coded answers on the gate requests (ids and one word) to the other's host | the curator's line |
| TP192 past its binding | a second family of reader installed on one host. If that host is not the one holding reader B's marks, a third copy (T10) of the 800 coded sides | the curator's line |
| The seventeen audit rows with no sheet (the handoff's filler 2) | what the repository's state file names: missing appraisals, a matched word-level outcome, blog coverage from G60 or Q85, a reread. TP181-status lists each row's | as TP181-status finds |
| TP196's arm with a frontier model | a paid or remote call, which the standing rules bar | the curator's word |
| U4.4, the sort (R42-TP177-agree and its sort) | the copy of the paired codes to one host, asked on 12 December | the curator's line |
| The cold-start contest (R42-TP165) and jobs Q87, Q88 | the rater set being staged. When it is, the contest moves ahead of everything but running units, as the handoff rules | the data collection thread |
| TP185's coping contrasts, if the provider's wording is not held (the two units of the first table, counted there once) | the source's own questionnaire and codebook | the data collection thread |
| U4.5 and U1.4(a), if TP193 finds nothing | a source with twenty or more dated texts a writer and her own rating beside each; a source with a trait form beside feedback from a task and from praise | the data collection thread |

## 6. Order, blocks and what to drop

**Order** (the handoff's, for the lines this repository holds): TP184, TP185, TP186, TP187, TP188, TP189, TP190, TP191, TP192, TP193; then TP194 and TP195, which are not the handoff's. TP183-qualify, TP181-status and the binding units of every card go into the first block together, since a binding can close its card. The builds of TP187, TP188, TP190 and TP191 start in the first block too. TP184's calibrations are the long CPU work: one at a time on each CPU lane, behind that lane's binding units. The filler of a CPU block is the dry list of amendment ID.

**Branch rules** (the handoff's, kept, except where a line says it is the analyst's):

- TP184: amendment HZ.
- TP185 and TP186 both met: the reports say the channel table can carry start conditions with a need and features, and the results thread tells the Theory and Research thread. For RAGE, who she holds responsible is entered as what RAGE does (rule 7). TP186's second design returns missed: start conditions are built from features of the event alone until a better reader. The analyst adds: if the second design cannot run, this branch waits, since the full-size description decides nothing.
- TP187's gradient and TP188 both fail: a channel reading is shown as a kind and never as a strength (amendment HZ).
- TP189: both gates fail: no mark is read and the card closes.
- The audit: the handoff keeps its rule of 12 December. By the state file the audit's first fifteen decisions have not been reached, so that rule has nothing to read yet.
- The talk-page second reader (G58) lands: its companion row is filed. No card here waits on its result; G64 and G65 wait only for its lane.
- The rater set is staged: R42-TP165 moves ahead of everything but running units.

**Drop order if the days run short** (first dropped first; the handoff's list read backwards for the lines held here, with the analyst's two cards ahead of them. The handoff gives its list without saying which end goes first; reading it as what to keep first is the analyst's inference, from its sentence that fillers sit behind every queue): TP195, TP194, TP193, TP192, TP191, TP190, TP188, TP187, TP189, TP186, TP185, and last TP184. The standing asks are never dropped. A dropped card keeps a binding unit that has already started. A card's description units are dropped before its registered ones. Jobs Q91 and G64 run even if TP189's CPU units slip: they are minutes, and the marks keep.

## 7. Guesses before data

The analyst's, marked as such; none is the curator's.

1. TP184: two or three of the eight adds clear their margins (talk pages and recalled events among them), and the count sits on the line of the display rule.
2. TP185: another person as the cause is met for anger above sadness and above fear. Fear below anger on expectation is met or just under its margin. The coping wording is not held, and those contrasts wait.
3. TP186: the full-size gain is above its band and under the margin that cleaner reading sets. The second design returns could not say.
4. TP186, inside a person: three or four of the seven tags are highest on their feeling (health on fear, family on sadness, food on disgust).
5. TP187: the gradient's calibration passes, and on real events her intensity follows how much it mattered more than nearness to a corner. Could not say.
6. TP188: RAGE and FEAR rank intensity above their bands on the first source and not on the second; the others could not say.
7. TP189: reader B passes its gate near the floor. Put-right is higher in anger than in sadness, and does not separate the pair better than who caused it.
8. TP190 closes at calibration for want of outcomes.
9. TP191: under matching the difference stays below zero, between the audit row's figure and zero; whether it clears its margin turns on how many texts the match keeps.
10. TP195: if it opens, the asking side wins under half of the unclear requests.

## 8. The return

- First line: for each CPU lane, whether it is dry and since which hour (amendment ID).
- A status table in the first return: every unit of this packet as landed, running, runnable, or blocked with its owner; and for each calibration and each made set its measured minutes.
- Each report: the registered call and its word, the margin and smallest size with the table they came from, the counts, the limit sentence, and for a miss the size ruled out.
- The closing table (R42-TP170) takes these cards in. Its time is unchanged.

## 9. Limits

- Recalled events are told after the feeling, on request for a named feeling. Nothing here reads a feeling as it starts.
- The made worlds are the analyst's guesses at the data's form. Each calibration unit reruns its made world at the source's own counts, and the margins used are those, not the figures printed in this packet.
- Five cards rest on made sets the agent builds to a written recipe (TP187, TP188, TP190, TP191, and TP195's one-share calibration). A recipe is not a tested operator: each closes before real data if its own made set cannot find what it plants.
- Figures that describe the record were taken from reports at 8353301 by a helper and spot-checked; the binding units are the first-hand check.
- Print lines rest on abstracts, on records and, where a line says so, on the analyst's memory; no full text was read (`PRINT_CHECKS_2026-12-15.md`).
- This packet carries no question for the curator. What waits on him is in the delivery note.

## 10. Where each line went

| Handoff line | Here |
|---|---|
| U4.1 | TP184 |
| U2.2 | TP185 |
| U2.3 | TP186 |
| U2.4(a) and (b) | TP187 |
| U2.5 | TP188 |
| U2.6 | TP189, jobs Q91 and G64 |
| U4.3 | TP190 |
| U4.2 | TP191, with its claim corrected from the record: the audited finding kept its direction |
| U4.6 | TP192 (waits past its binding) |
| U4.5, U1.4(a) | TP193 |
| U4.4 | carried (section 5) |
| U1.1 to U1.3, U1.4(b), U2.1, U2.4(c), U2.7, U3.1, U3.2, fillers 1 and 3 | the Sounding Line sheet of 15 December |
| Filler 2, the remaining audit rows | TP181-status. The repository's state file calls the seventeen rows blocked, so they count as zero hours (section 5) |
| Filler 4, simulated writers | TP196-bind; its frontier arm waits (section 5) |
| Print items 1 to 4 | `PRINT_CHECKS_2026-12-15.md`. Item 1 is the print line of TP187 and TP188. Item 4, the coping question's wording, was not reached: TP185-bind and the data collection thread |
| Rules 4 and 7; standing asks 19, 21, 22, 23 | amendment HX |
| Queues; the blocks | sections 0 and 6 |
| If the days run short | section 6's drop order: the handoff's order read backwards for the lines held here |
| What opens when | section 6's branch rules; amendment HZ |
| The study shelf's entries | TP192 (the check of the mark); TP196 (simulated writers); the rater set's contest is carried |
| Carried and waiting | the curator's, in the delivery note |

| The review's line | Here |
|---|---|
| The adds had no margins because the simulator refused a negative coefficient; use signed loadings; match the baseline's form for length | Its second part has the cause right; the square root its first part guesses at is not what happened. A check in the analyst's own script of 12 December refused a weight below zero, and the wrapper never ran it. The remedy is taken in spirit: the repaired script uses a weight's size, since its sign carries nothing in that world (TP184, amendment IC). A richer baseline for length was not added: the made score is a straight line in length by construction |
| The coping answer is a set of options; code them as indicators; its list of codes | Right on the form, and no unit reads it as a number (TP185). Its list could not be confirmed: the one related questionnaire wording found lists the options in the reverse order. So the codes are bound from the provider's own text or not used |
| Its two contrasts headed "Registered" for the coping answer | The first matches the handoff's own (powerless, sadness highest). The second is the review's alone and is printed as a description. Its third line, a description, breaks off where the paste ends |
| A forecast of the next wave with this wave held (its U5.2) | on record as an arm of R42-TP178, with its interval withdrawn: TP194 recomputes it |
| The blog corpus may carry the writer's own mood tags; drift of personal couplings on 852 writers (its U5.4) | TP193-blogfields and TP193-drift. The held corpus is the Blog Authorship Corpus; the record names no mood field |
| Votes split by how unclear the request was (its U6.2) | TP195, with a gate, registered as the analyst's |
| Openness against Extraversion on the recalled events (its reading of U1.4(a)) | TP193-traits: five traits are held there, as it says; no field splits feedback from a task and from praise, so it stays a binding |
| Topics recovered 18 of 21 scales on the worry narratives | not found on record: W9-TOP1 reads one forum source (5 of 5 traits, links of .09 to .16) |
| The floor trap, the clock, the facets, comfort repair, the plain meter on revisions (its U5.1, U5.3) | the Sounding Line sheet of 15 December, section 9 |
| The simulation (its U6.1) | the delivery note |
| Its verdicts on the results walk | not addressed here, at the curator's word |
| Its checklist for the curator and its lines that authorize work in his voice | not taken as his; nothing here depends on them |
| Part II of the review breaks off inside its fourth item; its sections 2 and 3 did not arrive | what arrived is answered in this table and in the Sounding Line sheet; nothing here rests on the missing part |
