# ToMpathy 0.3 engine: top-up packet of 12 December 2026 (Round 43)

*From the curator's analyst. It adds cards and reader jobs to the week packet of 9 December (`TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md`), which stays in force: nothing here cancels a running or queued job, and the lock (`END = 1797868800`) is unchanged. Read at branch `codex/0.3-engine`, f886ec4. The bundle is `PREFLIGHT_2026-12-12.zip`.*

## 0. Read first

**What this is.** The results thread's handoff of 12 December (`THEORY_HANDOFF_2026-12-12.md`, lines T1.1 to T1.5, T4.1, T6.1, R1) with a second model's review of it woven in, cut into cards. The curator's ask, as that handoff quotes it: "trying to harvest tests and inform future research directions, And then build us out for a full week, if possible." His words on cost: "Our overall goal is to efficiently use tokens, especially Fable tokens."

**Sizing, in hours.** Both CPU lanes have had nothing armed since Saturday 12 December (workstation 05:44 Pacific, Spark 06:18). A unit *can start today* when it, and the chain of this agent's own CPU units before it, needs nothing from a reader lane, from the curator or from another party; a calibration that follows its own bind counts. This packet holds 58 such units (24 on the cards, the audit's sorting unit and at most 33 audit rows; the rows on blog openings wait for a reader, so the audit's share is an upper figure), 8 that wait on this agent's own reader jobs, saved encodings or calibration (section 5 says on what and when), 4 that wait on a line of the curator's (card TP176), and 5 reader jobs. At this week's pace (1.88 reports an hour over the whole leg, 1.50 on its first day) the units that can start today are at most about 31 to 39 hours of sessions, and 13 to 16 without the audit. The longest CPU work is the nine calibrations of TP173, about 42 CPU-hours in all by last week's measured cost of one made data set. `pf_adds.py` runs three worker processes unless `PF_PROCS` says otherwise, so with one calibration at a time on each CPU lane that is about 7 hours by the clock, beside the report units; the report rate does not measure it. The hours from Saturday noon to the closing table are about 152. So for the CPU lanes this is a day to two days, not a week, with the audit (TP181) as the depth a block falls back on. The readers are booked as before: reader B to about Monday 14 December 12:42, then job Q90 here (about 9.7 hours); reader W to between Tuesday 20:05 and Friday 16:00 on G58. The delivery note gives the curator these figures as they are.

**Six-hour blocks.** Each CPU block opens with the next card in the order of section 6, keeps a card and its calibration in one block or the next, and names TP181 (the audit) as its filler.

**New in the bundle** (each with a selftest; every made world was run twice with identical output):

| File | Question | Made world |
|---|---|---|
| `pf_adds.py` | how large an add can come from nothing beside a noisy meter; a margin `m_adds` for `op_lead`'s add | itself, on `pf_lead.world` |
| `op_diff` | do two feelings' events differ on a rating, in standard units, with labels dealt again inside each writer; and which of two ratings separates the pair better | `pf_diff.py` |
| `pf_events.py` | can `op_blocks` find a need part at the level of one event, on a source where every writer recalls one event for each of the same feelings | itself, on `op_blocks` |

`op_lead.py`, `pf_lead.py` and `op_blocks.py` are the files of 9 December, byte for byte. `op_votes`, `op_cotravel` and `op_topics_extra` are used as qualified. `prior_cotravel_2026-12-03.txt` is the table `pf_cotravel.py` wrote in the bundle of 3 December, copied for the figures TP180 cites.

**Not built here.** TP178 needs the difference of two leads and a made panel for it. Neither is in the bundle: TP178-build is the agent's to build, and TP178-cal decides whether the real panel is read.

## 1. Terms

- **Plain features, the meter.** A writer's mean log word count and a reader's pleasantness (pleasantness less unpleasantness) of her texts.
- **The reading.** In R42-TP160, the forecast from her topic mix beside her mean tags (panel `both-<k>`); `topics-<k>` and `extra-<k>` are the two parts alone.
- **Add.** Skill of the plain features and the reading together, less skill of the plain features alone.
- **Margin of an add (`m_adds`).** The largest 95th percentile of the add over the made-world cells where nothing is planted (a reading that carries nothing beyond pleasantness and length, and a score unrelated to anything), at a source's own size and reader agreement. An add under it returns "could not say".
- **What the engine has:** seventeen need tags among nineteen tags, and ten channel readings.
- **Status.** The need formerly labelled Respect (amendment HN).
- **Description.** A unit that registers no direction; it earns no mark on the map.

## 2. Rulings and amendments

The rulings and amendments of 9 December (HB to HI) stand. Added:

- **HN. Status replaces Respect** in display labels, captions and new reports. Old reports and tag ids keep their wording.
- **HO. The engine reads no sex, age or demographic column,** as before. The curator's allowance of 12 December is for research units that return group statistics; no card here uses it.
- **HP. Standing asks.** (12) An add is read only against `m_adds` from a made world at its own source's shape. (13) A description earns no dot. (14) No count across sources is a result: each source prints its own margin. (15) Reports name what the engine has (section 1), not a round number of needs. (16) Each card starts with a binding unit that can close it. (17) A miss is reported with the size it rules out, and a miss from a test that cannot find its own planted effect is not a no. So every registered reading here has three outcomes: met; missed, where the whole interval lies under the margin; and could not say. Where the handoff's loss rule has two outcomes, the third is the analyst's reading of ask 17, and the delivery note lists it among the choices the curator can strike. From the review: (20) no new reader prompt that asks for an open judgement: the two prompts of section 3 are closed questions with their definitions printed; (21) each green is sorted by the form of its registered quantity before it is audited (TP181).
- **HQ. Display, from the handoff.** Readings come off the display for negotiations and forum replies (the branch rule of 9 December). Talk pages keep theirs until the full reading lands. Need tags are shown for a single event on recalled events. After TP173: if fewer than three of the eight adds clear their margins, the readings come off the display beside a meter on the sources that do not clear, and need tags and worry stay; with three or more, the readings are shown beside a meter as what kind of event it was.
- **HR. The dry line.** Amendment HH asked that the return's first line say when the CPU lanes are dry, with the hour. The return of 12 December does not. From this packet on, the first line of every return states it for each CPU lane, and a dry lane starts TP181 units without asking. Work listed as runnable in the unit table beside an unarmed lane is reported as a fault with its hours. This rule is the analyst's standing one, not a ruling of the curator's.
- **HS. Reader order.** Nothing here stops a running job. G61 and Q89 (minutes each) run at the first job boundary of their lanes after TP177-list is filed. If the list is filed today that is when G57 and Q81 end, so G58 and Q82 start those minutes later than they would have. Q90 follows Q83. G62 and G63 run at the first job boundary of lane W after their inputs arrive. The filler Q85, when it opens, reads the 852 authors of Q57's second roster first, so that a first unit can run before the roster ends.

Unchanged: nothing paid or remote; one scoring process a lane; research packs stay private; tests use data already held.

## 3. Reader jobs

| Job | Lane | What | Size | When |
|---|---|---|---|---|
| G61 | W | the two closed label questions of TP177 on its list of scored outcomes | the 58 outcomes of R42-TP160 and those of R42-TP163's units; minutes | the first boundary after TP177-list is filed (after G57 if it is filed today) |
| Q89 | B | the same, independently | minutes | the first boundary after TP177-list is filed (after Q81 if it is filed today) |
| Q90 | B | marks `finished` and `asks_back` on the answer sides, and `wants_to_learn` on the prompts, of TP179's second draw of 20,000 battles | 40,000 answer sides at 9,910 an hour for each mark, 20,000 prompts at 12,135 an hour: about 9.7 hours | after Q83 |
| G62 | W | the eight appraisal fields on the old and the new sentence of 616 revision events exported by the other repository's unit T92-export (1,232 sentences) | under an hour | opens on the curator's paste to both agents (section 5) |
| G63 | W | `finished` and `asks_back` on a gate sample of 600 answer sides of the second draw | minutes | opens on transfer T6, a copy of that sample to the workstation (section 5) |

The label prompt of G61 and Q89, given once for each outcome with the source's own wording of the item and nothing else about the study:

> Here is one question that people answered about themselves, or one score that was recorded about them: [wording]. Answer two things. A. Which of these three is it? NET: the person's own overall verdict on how something went or on how she feels in general (examples: how satisfied she was; how pleasant it was). SINGLE: about one particular need or thing in her life (examples: how competent she felt; how often she sees friends; how worried she is about money). OTHERS: set by what other people decided or did about her (examples: an award given by readers; how much her partner liked her; a role others granted her). B. Is it about something that has not happened yet or may happen (a worry, a concern, an expectation)? FORWARD or NOT. Reply with the two words only.

## 4. Cards

This is a top-up of the running packet, so units file under its registration as `docs/exchange/r48/R42-<unit>.md`, each with its limit sentence, and the closing table TP170 takes them in. Seeds are 0 unless a unit says otherwise. A calibration unit writes its table to its own path (`PF_OUT`); no table in a bundle is written over.

**TP182-qualify runs first,** beside the binding units: `python3 tools43/replay.py --selftests` and then `python3 tools43/replay.py --all` from the unpacked bundle, on each CPU lane that will run a calibration. The replay prints one line a table: identical, within one run, differs, or failed. A failed selftest or a failed table stops the units that use that file until it runs. A line that says differs holds nothing, since each calibration unit computes its own margin where it runs; the report gives every line as printed, with the library versions the replay prints.

**Operator words.** An operator's verdict comes back under the key `verdict` (`op_cotravel` uses `word`). `met` and `missed` are reported as they are. `undecided` is reported as could not say. `void` is reported as void with the operator's reason; it is not a miss and not a could not say.

### TP173. Calibrate the add (T1.1)

- **Claim.** The results thread's reading of the week, not the curator's: beside length and a reader's pleasantness, the readings add on five sources of eight (the events, talk-early, waves, coso and negotiation units of R42-TP160), and by its rough arithmetic an add of .02 to .04 can come from nothing. Round 42 printed every add with an interval and a shuffle count and no margin.
- **Data.** No text is read again. The eight units of R42-TP160: seven print three panels (`both`, `topics`, `extra`) and the coso unit prints `both` only. And the adds printed in R42-TP163's units (TP94a, TP94b, TP94g, TP95, and any add printed in TP92a, TP92b, TP119).
- **Ask.**
  - *TP173-bind*: for each of the eight sources and for the worry narratives at 1,152 writers: writers with the score (`PF_N`), the sample agreement of the two readers across writers (`PF_REL`), and `PF_BV` and `PF_BL` from that source's own plain fit, as `pf_adds.py` defines them (the standardised coefficients of the rating and of log words, the rating's divided by the square root of the agreement, the median over scores where a source has several). Per-writer forecasts are on record for coso only, and those files are not in the repository, so the bind rebuilds the plain columns for every source it cannot find them for, coso included, by rerunning that unit's comparison on its saved encodings.
  - *TP173-cal-<source>* (stories, coso, negotiation, forum, talk, waves-events, events, support, waves): `pf_adds.py` with those four settings, `PF_OUT` set to the unit's own table path so that the bundle's `pf_adds.txt` is never written over, and nothing else changed. Its table gives `m_adds` and the smallest planted add recovered.
  - *TP173-reread*: every printed add against its source's `m_adds`: "adds" where `op_lead.verdict(result, "adds")` was met and the estimate is at least `m_adds`; otherwise "could not say". For each of the seven sources that print them, the three panels side by side, so the report says whether the topics, the tags, or only the two together carry an add; coso has its `both` panel only and the report says so. Then the count that amendment HQ's display rule reads, with each source's margin beside it and never as the result.
- **Made world** (`pf_adds.py` on the world of `pf_lead.py`). At 1,000 writers, two readers agreeing at 0.75 and plain weights of 0.3 and 0.2. This bundle's table was made with 20 data sets in each cell with nothing planted and 5 in each planted cell (`PF_NULL=20`, `PF_PLANT=5`); a calibration unit runs the script's own 100 and 20.
  - With a score unrelated to anything, the add had a median of 0.000 and a 95th percentile of 0.054. Both skills are noise there, and so is their difference. The margin `m_adds` is the largest 95th percentile of the add over every cell with nothing planted, and here that cell set it: 0.054.
  - With a reading that carries nothing beyond pleasantness and length, the add's 95th percentile was 0.006 where it measured pleasantness as well as the reader did, 0.017 where it measured it more cleanly and 0.022 where it measured it almost without noise.
  - Where the readers' true reliability was 0.65, under the agreement measured, the near-perfect reading's add had a 95th percentile of 0.053, and the rule with no margin was met in 5 of 20 data sets: an add from nothing. At the margin it was met in 1 of 20, and in no other cell with nothing planted in more than 0 of 20.
  - So at this size an add of up to 0.054 can come from nothing, above the results thread's rough .02 to .04.
  - A planted extra was recovered at the margin in at least four data sets of five from a median add of 0.111 (cell EXTRA_0.3); one cell down, a median add of 0.048 was met at the margin in 1 of 5.
  - These settings are no one source's. The nine sources run from 511 to 2,948 writers and from 0.73 to 0.97 agreement, and each calibration unit gives its source its own margin.
- **Reading.** An add under its margin returns as could not say. An add above it is a statement about that source only.
- **Limit.** One score a world: a source read as the mean over several scores has a narrower spread, so the margin is on the safe side for it. The weights come from a fit that takes the rating's noise as the only noise in the plain columns. Two readers who share a blind spot agree too well; the grid's upper step is the allowance for that.
- **Print.** No search was made; a margin for an add beside an unreliable covariate is standard measurement-error reasoning and is not called new.
- **Units.** TP173-bind, nine TP173-cal-<source>, TP173-reread.

### TP174. Anger, sadness and fear: who did it, or whether it can be undone (T4.1)

- **Claim.** The curator's sketch, not ruled: "Rage is a prediction of a loss that. and then also a prediction of the ability for it to raise, to rise back up." His words on the block: "We've actually struggled with that specific relationship between sadness, fear, and rage." Print's: anger is marked by another person's responsibility and fear by uncertainty (Smith and Ellsworth 1985, DOI 10.1037/0022-3514.48.4.813; Lerner and Keltner 2001, DOI 10.1037/0022-3514.81.1.146).
- **The print unit is done,** at second hand: a helper read page text of the papers, no table was read first-hand, and what it opened is filed as `PRINT_CHECKS_2026-12-12.md`. The source paper for the recalled events (Troiano and others 2023, DOI 10.1162/coli_a_00461) shows mean appraisals by feeling only as a shaded figure whose values could not be read, so the computation is needed. Its text describes trends without figures: anger high on others' responsibility, fear low on anticipated consequences. The helper's notes do not say whether each is set against the other feelings or within the feeling's own profile, and the text sets no anger against sadness and gives nothing for her own or others' control. So readings 2 and 3 below run the way the source paper's description leans, on these same events; none of the three contrasts is given in print, and reading 1 has no print figure at all. The 1985 paper was not opened; a 1988 paper by the same authors relays its six dimensions, with human agency and situational control as two separate ones, so the review's point that control is not one thing stands at second hand.
- **Data.** Recalled events (6,600 events, 2,379 writers, thirteen assigned feelings) and the writer's own 22 ratings of each (21 appraisals and intensity; `RATINGS` in `w39_event.py`). There is no column named certainty; `predict_event` and `predict_conseq` stand nearest. `z` = the 22 ratings in that order, then two built columns, each a sum of ratings standardised over all events: `undo` = the larger of `self_control` and `other_control`, less `chance_control`, less `accept_conseq`, plus `effort` (the review's composite for whether it can be undone); `who` = `other_responsblt` less `self_responsblt`. `NAMES` = the 22 names, then "undo", "who".
- **Ask.**
  - *TP174-bind*: events and writers for anger, sadness and fear; writers with two or more events; the scale of the ratings.
  - *TP174-cal*: `pf_diff.py` with `PF_EVENTS` set to the two smallest of the three feelings' event counts and `PF_OUT` set to the unit's own table path. Its table gives `m_d`, `m_pair` and the smallest planted difference found.
  - *TP174-pairs*: `r = op_diff.run(z, label, a, b, writer, pairs=[("other_responsblt", "self_control"), ("who", "undo")], B=2000, n_shuffle=200, names=NAMES)` for anger against sadness (a is anger), fear against anger and fear against sadness (a is fear), with every column's difference printed. Registered, each returning met, missed or could not say:
    1. His sketch: `op_diff.verdict(r, "higher", col="self_control", m=m_d)` for anger against sadness.
    2. Print's on anger: `op_diff.verdict(r, "separates_better", pair="other_responsblt|self_control", m=m_pair)` for anger against sadness.
    3. Print's on fear: `op_diff.verdict(r, "lower", col="predict_conseq", m=m_d)` for fear against anger and for fear against sadness.
  - Descriptions, registered nowhere: the difference on `undo` (his sketch in the review's form; registering it too would give reading 1 a second chance), and `who` against `undo` as a pair.
- **Made world** (`pf_diff.py`: 2,400 writers with one to six events each, about 416 events a feeling, ratings 1 to 5, a writer's habit of rating high or low; 40 corpora a cell).
  - With no difference planted, the standardised difference had a 5th percentile of minus 0.11 and a 95th of 0.11 over the corpora. By the rule with no margin it was read "higher" in 0 of 40 corpora and "lower" in 2 of 40.
  - The margin `m_d` is the 95th percentile of the size of that difference: 0.137. At it, a planted difference of 0.3 standard units was read "higher" in 39 of 40 corpora, 0.2 in 30 of 40, 0.1 in 6 of 40, and nothing planted in 0 of 40. The smallest found in at least four corpora of five was 0.3.
  - Which rating separates the pair better. The margin `m_pair` (0.189) is the larger 95th percentile of the gap between the two ratings' differences, over the cell with nothing planted and the cell where both ratings differ by the same 0.3. At it, one rating at 0.4 against another at 0.1 was read as separating better in 33 of 40 corpora; 0.3 against a rating that does not move, in 23 of 40; two ratings both at 0.3, in 2 of 40; nothing planted, in 0 of 40.
  - A built column carries a shift diluted by its parts that do not move. The sum of a rating that moves by 0.3 and one that does not was read "higher" at `m_d` in 30 of 40 corpora, where the rating itself was read in 39 of 40. `undo` is built from five ratings, which is the second reason it is a description here.
- **Reading.**
  - His sketch (1): met, her own control is higher in anger than in sadness by at least the margin. Missed, the whole interval lies under the margin, and the sketch loses on this contrast at that size. Otherwise could not say.
  - Print's on anger (2): missed means others' responsibility separates the pair no better than her own control by the margin, and print's loses.
  - Readings 1 and 2 can both be met: an event another person caused can also be one she can still undo. `who` against `undo` then describes which separates the pair better.
  - Print's on fear (3) runs the way the source paper's text describes fear. Met gives its size. A miss would sit against that description on the paper's own events, and is reported as something to check before it is read.
- **Limit.** Events were recalled for an assigned feeling, and ratings were given after the fact by the writer. Missed says only that the interval lies under the margin. In the made world a true difference of 0.1 was read in 6 of 40 corpora, so could not say is the likely word for a small real difference; TP174-cal gives these figures at the real counts.
- **Print.** Beyond the papers named, no search was made for this contrast on self-rated recalled events; it is not called new.
- **Engine.** The trigger for RAGE in the channel table, which the Theory and Research thread keeps: a term for who did it, or a term for whether it can be undone.
- **Units.** TP174-bind, TP174-cal, TP174-pairs.

### TP175. Need tags on a second source (T1.4)

- **Claim.** The engine's own (F2 of 9 December): the tags mean the needs they are named for. R42-TP161-writer met it on recalled events (mean gain .028, rotated band .004 to .017, both halves).
- **Data.** ISEAR as held: 7,666 reports from 1,096 respondents, about seven a respondent, each for a feeling she was asked to recall (`EMOT`). The held projection keeps four of the respondent's own answers: `PLEA` (how pleasant, three steps), `EXPC` (whether she expected it, three steps), `INTS` (how intense) and `CAUS` (who or what caused it, four categories). No answer on coping or control is held. Four usable answers is the handoff's floor for this line, and it is met with nothing to spare.
- **The level, changed by the analyst.** R42-TP161's registered unit read writers: her mean tags against her mean ratings, with her shares of assigned feelings as the base. On this source a respondent recalls one event for each of the same seven feelings, so her shares are the same as everyone's and the feeling cannot be held at her level. The handoff's question is about the event ("the writer's own answers about the event beyond the feeling she was asked to recall"). So the registered unit here reads events: a row is a report, the base is that report's own feeling, and whole respondents are folded, drawn and shuffled together. On the first source that form is on record as a description (R42-TP161-text: a mean gain of .029, interval .026 to .032). The respondent level is printed beside it here as a description. The delivery note lists this change as the curator's to strike.
- **Ask.**
  - *TP175-bind*: reports by respondent and by feeling (one report for each of seven feelings, and how many are missing; this card's level rests on that design, so if the file shows another the report says so first); the counts and steps of the four answers; `CAUS` as two indicators (herself; another person) with their shares; whether the source file holds further answers of her own that the projection dropped; whether the ten channel readings and the seventeen need tags are saved for all 7,666 reports, and if not, the encoding pass they need on the engine's own lane.
  - *TP175-cal*: `pf_events.py` with `PF_NW` (respondents), `PF_NF` (feelings), `PF_DROP` (the share of reports missing), `PF_M` and `PF_STEPS` (the scores and the steps of each) and `PF_IND` (the mean share of the two indicators) at the bound figures, and `PF_OUT` at the unit's own path. **Pass rule:** the registered rule is met in at most one data set of twenty in every cell whose need part carries nothing, and the table names the smallest planted need part found in at least four data sets of five. If the first half fails, TP175-event is not run and the card returns the table as its finding.
  - *TP175-event*, registered: `r = op_blocks.run(Y, {"feeling": onehot, "channel": chan, "need": need}, respondent, ["feeling"], [("need_after_all", ["channel"], ["need"])], rot={"need": rot}, n_folds=5, ridge=1.0, B=2000, n_shuffle=200, seed=0, score_names=NAMES)`. Rows are reports. `Y` = the five scores (`PLEA`, `EXPC`, `INTS` and the two indicators), named in `NAMES`; `onehot` = the report's feeling; `chan` and `need` = its ten channel readings and seventeen need tags; `rot` = 200 rotated copies of the need heads, as TP161 made them. Then `op_blocks.verdict(r, "adds", m=0.01, step="need_after_all", group="all")`.
  - *TP175-halves*: the same call and verdict in each half of the respondents.
  - *TP175-respondent*, a description: TP161-writer's form on her means over her reports. Her shares of feelings carry nothing there, and the report says so.
- **Made world** (`pf_events.py`: 1,096 writers, each writing one text for each of seven feelings; five scores cut into three, three, four, two and two steps; 20 data sets a cell).
  - With scores unrelated to anything the registered rule was met in 0 of 20 data sets. The mean gain had a 95th percentile of 0.010, which is where the floor of .010 sits.
  - **What the rotated band is for.** A score that follows her own way of answering, the same for all her texts and along no named head, gave the need tags a mean gain of 0.038. Without the rotated band the rule was met in 20 of 20 data sets; with it, in 1 of 20. A score that follows what this one event was about, again along no named head: 20 of 20 without the band and 0 of 20 with it. Seventeen directions of any kind pick up part of whatever is in a text, and the band is what tells the named tags from that.
  - Scores that follow the feeling alone, or the channel readings alone: 0 of 20 and 0 of 20. Over every cell whose need part carries nothing, the rule was met in at most 1 of 20.
  - **A planted need part** (the tags' readings beyond what the channels and the feeling carry). At size 0.1 the mean gain was 0.064, found in 20 of 20 data sets. At 0.05: 0.022, found in 17 of 20. At 0.03: 0.011, found in 5 of 20. The smallest found in at least four data sets of five was 0.05. The first source's gain was .028 at the writer level and .029 at the event level, between the two larger of those sizes.
  - **What a miss is worth.** The operator's `missed` includes a gain that sits inside the band with its interval above zero. With a need part truly there, it said missed in 6 of 20 data sets at size 0.03, 2 of 20 at 0.05 and 0 of 20 at 0.1. So a miss rules out a need part of the size 0.1 gave and is weak against anything smaller.
- **Reading.** Met in the whole and in both halves: need tags are shown for single events on both sources. Missed, as the operator defines it (the gain's whole interval under .010, or the gain inside the rotated band with its interval above zero): R42-TP161 stands as one source and says so, with the size TP175-cal could find beside it. Undecided returns could not say. Void is reported as void.
- **Limit.** Five short scores against TP161's twenty-seven ratings, and the made scores are cleaner than a respondent's answers. The made heads are random directions, and the steps of the scores are settings until the bind gives the real ones. The engine reads no country, sex or age column of this source.
- **Print.** The source's codebook was looked for and not reached. A paper on the same study lists its questions without variable names (`PRINT_CHECKS_2026-12-12.md`, item 10), so which further answers the file holds is the bind's to read from the file. No search was made for an earlier use of this test. A second source for a result already met is a replication and is not called new.
- **Units.** TP175-bind and TP175-cal start today. TP175-event, TP175-halves and TP175-respondent open when the calibration passes and the readings and tags are saved for every report: the same day if they are, after an encoding pass if not.

### TP176. The writer against the reader (T1.5). Runs only on the curator's line

- This card is held for the curator's word, as the handoff says. The review wrote an approval in his voice; that is the review's sentence, not his. The paste block carries the line that opens it, and he can strike it.
- **Claim.** The handoff's two asks of it: a made world that shows it can fail, and the writer's and the readers' ratings each compared against the same plain meter.
- **Data.** The 1,200 recalled events that five readers each rated on the same ratings (6,000 reader ratings, 1,217 readers, no self-ratings), and the writer's own ratings of those events.
- **Ask.** *TP176-bind*: writers behind the 1,200 events and events a writer; the agreement of the five readers on each rating (split of the readers); both reader models' pleasantness for these texts and their agreement across these events. *TP176-cal*: `pf_lead.py` as TP160's calibration ran, and `pf_adds.py`, at this shape, each table written to the unit's own path. *TP176-writer*: for each rating, `op_lead.run(y, reading, plain, folds=folds, group=writer, rel_b=[1.0, agreement])`. Rows are events. `group` names the writer of each event, so whole writers are resampled, and `folds` puts all of a writer's events in one fold. `y` = the writer's own rating; `reading` = TP160-events' panel `both-16` refit at event level with its topics fitted inside each fold; `plain` = log words and the reader model's pleasantness. *TP176-readers*: the same with `y` = the mean of the five readers. One table: lead, corrected lead and add for each rating under both, with `op_lead.word` at this shape's margins and adds read against `m_adds`.
- **Reading.** The engine reads the writer if corrected leads on her own ratings are kept on more ratings than on the readers' means, each with its margin beside it. It reads what any reader sees if the readers' means are kept and hers are gone. It can fail both.
- **Limit.** 1,200 events; five readers' means are more reliable than one writer's rating, which alone lowers her leads. The calibration prints that gap with nothing planted.
- **Print.** No search was made. Setting a writer's own report against observers' ratings of the same text is a standard comparison and is not called new.
- **Units.** TP176-bind, TP176-cal, TP176-writer, TP176-readers.

### TP177. The sort, registered before any new comparison (T1.2)

- **Claim.** The Theory and Research thread's (its walk of 9 December): pleasantness wins where the outcome is a net verdict on how it went, and the readings keep their lead on a single need and on what other people decide about her. The results thread's addition: the readings lead where the score looks forward, as worry does.
- **Ask.** *TP177-list*: one file with every scored outcome of R42-TP160 (58 outcomes) and of R42-TP163's units, each with its source's own wording and no result. *G61* and *Q89* label it (section 3). *TP177-agree*: agreement of the two label sets on each question (kappa), and the list of outcomes they split on. *TP177-sort*: on outcomes both labelled alike, the corrected lead by label with sources as blocks, and a permutation of labels inside each source (2,000 draws). A label with fewer than six outcomes returns could not say.
- **Reading.** On the outcomes already scored this is a description: the claim was written after those leads were seen. It is registered for outcomes whose first corrected lead lands after TP177-list is filed (the full talk-page reading, and the units that wait on Q82, Q83 and G58). There NET loses if its corrected lead is not below the others under the permutation. For forward-looking scores the handoff writes "The same rule for forward-looking." Its claim for them runs the other way (the readings lead there), so here FORWARD loses if its corrected lead is not above the others under the same permutation. That reading of the sentence is the analyst's.
- **Limit.** Two reader models are not two people. Their agreement is printed, and a question with kappa under .6 is not read.
- **Print.** No search was made; the sort is not called new.
- **Units.** TP177-list starts today. The two label jobs run at the first boundary of their lanes after the list is filed (Sunday 13 December, morning, by the recorded estimates, if it is filed today), and TP177-agree and TP177-sort follow them.

### TP178. Does the lead grow when the score comes later than the text? (T1.3)

- **Claim.** The results thread's: a reading carries something about what has not happened yet that a verdict lacks.
- **Data.** The worry narratives (1,152 writers, three waves, 3,456 person-waves), with reader W's pleasantness on 6,692 of 6,693 narratives.
- **Not in the bundle.** No operator here takes the difference of two leads, and the analyst built no made world for one. TP178-build is this agent's to build, both parts, and the calibration decides whether the real panel is read at all.
- **Ask.**
  - *TP178-build*, part one, the operator: the corrected lead at the next wave less the corrected lead at the same wave, from two `op_lead.run` fits on the same writers and the same folds, with whole writers drawn once for both in the bootstrap so that the two leads share every draw. Its selftest shows that the difference of a lead with itself is exactly zero in every draw.
  - *TP178-build*, part two, a made panel at this size and drop-out, by this recipe. A writer has a stable part and a part that changes by wave; a score at wave t follows both; her text at wave t carries both through pleasantness, read by a meter at the measured agreement. Cells: (i) the reading carries nothing forward (it measures the same pleasantness more cleanly); (ii) the same with a score that leans on her stable part more at the next wave than the meter can see; (iii) the reading carries a part of next wave's change at sizes 0.1, 0.2 and 0.3; (iv) the review's arm: next wave's score forecast with this wave's score already in the base, with the score's own noise at the measured repeat. 20 panels a cell.
  - *TP178-cal*: the rule must pass in under a tenth of the panels of (i) and of (ii), and the unit names the smallest size of (iii) it finds in 16 of 20, and the margin it used.
  - *TP178-waves*: the real panel, only if the calibration passes.
- **Reading.** Loses if the difference's interval lies below zero. Inside the calibrated margin it is could not say.
- **Limit.** Three waves. A stable trait can pass for foresight, which is what cell (ii) is for.
- **Print.** No search was made; not called new.
- **Units.** TP178-build and TP178-cal start today. TP178-waves exists only if the calibration passes.

### TP179. What approval trains: a second draw (T6.1)

- **Claim.** Published page: "It's training models based upon quick System-1 approval clicks". His words on the block: "Treat them like a decision like any other." Last week: the answer a reader marked as finishing the job won 332 of 437 length-matched pairs (R42-TP162-fit-20000; margin .187).
- **Binding, done from the record.** The held release has 57,477 battles and 20,000 were read, so 37,477 are held and unread. The preparing script makes only draws of 300 and 20,000.
- **Ask.** *TP179-draw*: extend the preparing step to a second draw of 20,000 battles from the 37,477 outside the first draw, by the first draw's own rule of selection applied to the remainder, as blind rows (`id`, `prompt`, `a`, `b`), and a gate sample of 300 of them. *Q90* marks it (section 3). *TP179-cal*: R42-TP162's made world at the new draw's counts, its table written to the unit's own path. *TP179-fit*: R42-TP162-fit's call and rule on the new draw, with length-matched pairs printed. The registered margin is .187, as the handoff takes it from the first draw. TP179-cal's margin at the new draw's counts is printed beside it; if it is the larger, met needs the larger, and a value between the two returns could not say. *TP179-back*, a description: among pairs where one answer hands the turn back (`asks_back`) and the other finishes, how often the one that finishes wins, in the same model with both marks. A second description: the fit split by `wants_to_learn`, since the release has no field for the kind of prompt.
- **Gate.** `finished` passed its gate at kappa .68 on the first draw, and `asks_back` reached .84 there as a description. A gate on the new draw needs reader W on its 600 answer sides (job G63), which needs that sample on the workstation (transfer T6 in the paste block, the curator's to strike). Without it the fit is filed with the first draw's gate and says so.
- **Reading.** Loses if the finished side's log odds on the new draw do not clear .187.
- **Limit.** One reader's mark; votes are quick choices between two answers, not a measure of what helped. `asks_back` has passed no registered gate, which is why its contrast registers nothing.
- **Print.** No search was made; not called new.
- **Units.** TP179-draw and TP179-cal start today. TP179-fit and TP179-back follow job Q90 (about Monday 14 December, late evening).

### TP180. The Belonging and Compassion tags, conditionally (R1)

- **Claim.** His, of 29 November: "belonging is Kindship Index, evidence of Kindship Index in the immediate environment", with caring for someone weighted by the same index. The Theory and Research thread's guess: where someone close to the writer is hurting, the two tags travel together above the band of rotated directions, and elsewhere they sit near zero.
- **The analyst's substitution.** The handoff waits for a reader to mark such texts. The worry narratives already carry the writer's own answers on concern for loved ones (`mental_lovedones`, `physical_lovedones`, `safety_lovedones`), so no reader pass is needed. Her stated concern stands in for the reader's mark.
- **Ask.** *TP180-bind*: the names of the two tags in the saved set of nineteen (if either is absent the card closes with that as its finding); whether the three answers are held at each wave or once a writer; the counts in each third. *TP180-cotravel*: `mark` = 1 for a narrative written at a wave where her mean of the three concerns lies in the top third of all person-waves, 0 in the bottom third, minus 1 otherwise (if the answers are held once a writer, the thirds are of writers, and the report says so). `r = op_cotravel.run(a, b, mark, writer, a_rot, b_rot, B=2000)` with `a`, `b` the two tags' readings and 200 rotations of the two heads together. Registered:
  1. Supported: `op_cotravel.verdict(r, "together_when_marked")` and `op_cotravel.verdict(r, "more_when_marked")` are both met.
  2. Loses: `op_cotravel.verdict(r, "unrelated_in_both")` is met.
  3. The first met and the second not: the tags travel together everywhere, a general factor. Reported as that; it is not support.
- **Made world** (`pf_cotravel.py` of the bundle of 3 December; its table is copied here as `prior_cotravel_2026-12-03.txt`; 30 corpora a cell, a reader's mark agreeing with the truth at kappa .6, about a tenth of texts marked).
  - A correlation of .3 planted in the marked texts only: the second verdict was met in 22 of 30 corpora at about 300 marked texts, 29 of 30 at about 600 and 30 of 30 at about 1,200. With a mark at kappa .4 and about 700 marked texts: 29 of 30.
  - The same .3 in every text, a general factor: the first verdict was met in 30 of 30 and the second in 3 of 30. That is why support needs both.
  - Nothing planted: the second verdict was met in at most 2 of 30, and the loss rule in 0 of 30 at about 300 marked texts, 9 of 30 at about 600 and 28 of 30 at about 1,200: with few marked texts the card cannot lose, and at this card's size it can.
  - That made world did not run at this card's shape (a third of the narratives marked, a third unmarked, a third left out; about 2,200 in each). With about 2,200 marked narratives the marked side is larger here than in any of its cells.
- **Reading.** As registered. Anything else returns could not say.
- **Limit.** Her stated concern is not a mark that someone is hurting in this text, and how well it agrees with one is not known; the made world covers marks down to kappa .4.
- **Print.** No search was made; not called new.
- **Units.** TP180-bind, TP180-cotravel.

### TP181. The audit of greens (the handoff's first filler)

- **Data.** `RESULTS_TABLE_2026-12-12.csv`, the rows whose `repository` is `tompathy (engine)` and whose `colour` holds the word green: 50 rows. Nine are Round 42 rows.
- **Ask.** *TP181-class*: one table, before any audit unit runs, sorting each row by the form of its registered quantity (ask 21): (A) a reading of text against a score: the head-to-head of TP160, `op_lead` with length and a reader's pleasantness and its word at that source's margins; (B) a gain from adding a block: `op_blocks` with the plain features in the base and a rotated band; (C) a recorded act or choice: the row's model with the plain features as covariates (`op_votes` where it is a vote). And for each row whether it already has those controls: the Round 42 rows do, and an older row re-read by R42-TP163, TP164 or TP166 takes that unit's word. Those are skipped and listed. Then, oldest first, *TP181-<row>* for the rest, on sources where a reader's pleasantness is saved.
- **Reading.** Each returns kept, gone or could not say, with the size it rules out.
- **Branch.** The handoff's rule reads the first fifty greens checked. This repository has at most 33 to check, so the rule is read here on the first fifteen: if more than five of them come off, the audit moves ahead of every card not yet started. That reading of the rule is the analyst's.
- **Print.** None: an audit of this repository's own rows.
- **Units.** TP181-class and at most 33 TP181-<row>. Rows on blog openings wait for a reader's pleasantness on the openings (section 5), and TP181-class says how many those are, so the number that can run today is that many fewer.

## 5. Opens when

**Behind this agent's own reader jobs, saved encodings or calibration** (8 units, counted apart from the units that can start today):

| Units | Wait on | When |
|---|---|---|
| TP175-event, TP175-halves, TP175-respondent | TP175-cal passing at the bound shape, and the readings and tags being saved for every report (TP175-bind says) | the same day if they are saved; after an encoding pass on the engine's lane if not |
| TP177-agree, TP177-sort | the label jobs G61 and Q89, which follow TP177-list | when G57 and Q81 end, if the list is filed by then: Sunday 13 December, morning, by the recorded estimates |
| TP178-waves | TP178-cal passing | after the agent's own build |
| TP179-fit, TP179-back | job Q90 | about Monday 14 December, late evening |

**Waiting on someone else** (counted as zero hours):

| Line | Waits on | Owner |
|---|---|---|
| TP176, all four units | the curator's line in the paste block | the curator |
| G63 and a gate on the second draw | transfer T6: a copy of the second draw's gate sample (300 battles, 600 answer sides, blind rows) from Spark to the workstation, after TP179-draw writes it | the curator |
| G59, carried from 9 December | transfer T7: a copy of the first draw's 20,000 blind battles from Spark to the workstation, which is the local input G59 has been missing | the curator |
| G62 | the other repository's export of 616 revision events, handed across on the workstation; the result goes back the same way for its unit T92-meter | the curator's paste to both agents |
| TP177-sort as a registered test | outcomes whose first corrected lead lands after TP177-list is filed | this agent's own reader passes (Q81, Q82, Q83, G58) |
| TP181 rows on blog openings | a reader's pleasantness on the openings (the fillers G60 and Q85) | this agent's reader lanes, after the listed jobs |
| The meter's second reader on negotiations (the handoff's second filler) | already queued: Q82 is reader B's pass over the stories, CoSoWELL, negotiation and forum texts, and TP171 reads it | this agent |
| The cold-start contest (TP165, Q87, Q88) | staging of the rater set. The data collection thread's note of 12 December corrects its earlier one: the rater set's survey, conversation and utterance files are already held in the other repository, so this needs a staging line under the engine's rule and not a fetch. When staged it moves ahead of everything but running units, as the handoff rules | the data collection thread and the curator |
| R2. Progesterone after an affiliation film | whether the posted data can be reached, and its terms | the data collection thread |
| The review's writer-specific tables on 852 blog writers | no reader's pleasantness is saved for any blog opening, and the tags and the channel readings are two readouts of one encoding. Not carded | none |
| The review's topics against the meter on the forum trait set | that set is sealed in the other repository. For the eight sources here, TP173-reread prints topics alone beside the meter | none |
| Carried from 9 December: TP170 (the closing table, Friday 18 December 20:00), TP166-TP152-talk-W | unchanged | clock, none |

## 6. Order, blocks and what to drop

**Order** (the handoff's, for the lines this repository holds): TP173, TP174, TP175, TP177, TP178, TP179, TP180. TP182-qualify and the binding units of every card go into the first block together. TP181 is the named filler of every CPU block. TP173's nine calibrations are spread over both CPU lanes, largest sources first.

**Branch rules.** TP173: amendment HQ. TP175-cal fails its pass rule at the bound shape: TP175-event is not run, and the card returns the table. TP175 met: need tags on both sources; missed: one source. TP178's calibration fails: the real panel is not read. More than five of the first fifteen greens checked come off: TP181 moves ahead of every card not yet started (card TP181 says how this reads the handoff's rule). The talk-page full reading lands: its word replaces the provisional one, and its add is read against the talk calibration of TP173.

**Drop order if the week runs short** (first dropped first; the handoff's order read backwards): TP180, TP179, TP178, TP177, TP175, TP174. Job Q90 runs even if TP179 is dropped: reader B is free from Monday and the marks keep. TP173, the binding units and the standing asks are never dropped. If a reader pass would end after the closing table, the rule of 9 December stands: the lane's second-reader passes are cut first.

## 7. Guesses before data

The analyst's, marked as such; none is the curator's.

1. TP173: the adds on events, talk-early and waves clear their margins; coso and negotiation do not. So three, and the display rule keeps the readings beside a meter on those three.
2. TP173: where an add clears, the topics alone carry most of it.
3. TP174: others' responsibility separates anger from sadness better than her own control does; her own control returns could not say; fear is lower on `predict_conseq` against both.
4. TP175: the gain is above zero and under .010 on four answers.
5. TP177: the two labellers agree above .6 on FORWARD and near it on NET.
6. TP179: the finished side clears .187 again; the answer that hands the turn back wins less often (a description).
7. TP181: most older greens on text come back kept on pleasantness-like scores and gone on others.
8. TP178: the calibration finds a carried part of 0.2 or more and no smaller; the real difference returns could not say.
9. TP180: the two tags travel together in both thirds, a general factor, which is not support.

## 8. The return

- First line: for each CPU lane, whether it is dry and since which hour (amendment HR).
- A status table in the first return: every unit and job of this packet as landed, running, runnable, or blocked with its owner.
- Each report: the registered call and its word, the margin and where it came from, the counts, the limit sentence, and for a miss the size the calibration could have found.

## 9. Limits

- A calibration is a made world of the analyst's; each unit reruns it at its source's own counts, and those margins are the ones used.
- Figures that describe the record were taken at f886ec4 by a helper and spot-checked; the binding units are the first-hand check.
- This packet carries no question for the curator. What waits on him is in the delivery note.

## 10. Where each line went

| Handoff line | Here |
|---|---|
| T1.1 | TP173 |
| T1.2 | TP177, G61, Q89 |
| T1.3 | TP178 |
| T1.4 | TP175, registered at the level of the event (the card says why) |
| T1.5 | TP176, on the curator's line |
| T4.1 | TP174 (its print unit is done) |
| T6.1 | TP179, Q90, G63 |
| T6.2 | section 5 (staging) |
| T6.3 | stays closed |
| R1 | TP180 |
| R2 | section 5 (data collection) |
| Filler 1 | TP181 |
| Filler 2 | section 5 (already queued as Q82) |
| Filler 3 (two made worlds for the settling-point claim) | not this repository. Its designer wrote it for the simulation, and the delivery note says where it stands |
| Print items 1 to 4 | items 1 and 2 are TP174's print unit; all four are filed in `PRINT_CHECKS_2026-12-12.md` with what was and was not reached. No card waits on one |
| The three carried Round 40 units (R40-TP127-followup, R40-TP123-timing, R40-TP125-forum) | not registered again in this packet. The handoff asks that their saved results be read first |
| Queues; the six-hour blocks | section 0 and section 6 |
| If the week runs short | section 6's drop order, the handoff's order read backwards for the lines held here |
| What opens when | T1.1: amendment HQ. T1.4: TP175's Reading. T4.1's print: it did not answer the question, so TP174 computes, and the delivery note carries that for the Theory and Research thread's channel table. The audit's rule of a third: TP181. The rater set and the talk-page reading: sections 5 and 6. T2.1, T3.1, T4.2 and T5.1: the Sounding Line top-up |
| Carried and waiting | the writer against the reader is TP176. The friendship set's form, the agreement for the trait and daily-stress set and the terms of the arena release with user ids are the curator's, in the delivery note. TP179 reads blind rows that carry no user id |
| T2, T3, T4.2, T5, T7, T8, R3, R4 | the Sounding Line top-up |

| The review's line | Here |
|---|---|
| A reliability grid for the meter (its ask 19) | `pf_adds.py` runs each calibration at the measured agreement, a tenth under it and a twentieth over it |
| Log word count and a curve on pleasantness in the meter (19) | R42-TP160 already prints a nonlinear plain variant; no change |
| T1.2: three yes-or-no labels | TP177 keeps the handoff's two questions as closed questions with definitions |
| T1.3: an arm with this wave's score in the base | TP178, cell (iv) |
| T1.4: bind the source's own columns | TP175-bind |
| T1.5: a shared stereotype and a slice where writer and readers diverge | TP176 compares both against one meter; the slice is not carded |
| T4.1: two control dimensions; three contrasts; uncertainty about what follows | TP174 (the columns as held; no certainty column) |
| T6.1: split by kind of prompt | TP179, by `wants_to_learn`, a description |
| T6.4: a closed three-way stance rubric | not carded: flattery stays closed at its gate by the rule of 9 December |
| T11.1, T11.2 | section 5 |
| Its statement that R42-TP160 left the topics out | differs from the record: the registered reading is topics beside tags |
| Its rulings written in the curator's voice | not taken as his; TP176 waits on his own line |
