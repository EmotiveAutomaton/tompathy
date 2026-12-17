# ToMpathy 0.3 engine: packet of 16 December 2026, part two (cards TP197 to TP200)

Written by the analyst on 16 December 2026, Pacific. The packet of 15 December, its addendum and this morning's interrupt sheet (amendment II, the three bindings) stay current. This packet adds four cards on one outside question. It carries no questions for the curator. Read at this repository's head `6d09bf2`.

## 0. Read first

**The question.** An outside reader who works in active inference asked, in the curator's paraphrase: take two people who are doing equally badly overall, with different needs unmet. What does each do next? Would an account that tracks all five needs and keeps one number for how good or bad things are predict the same choices?

**What this repository can add.** Its sources carry labelled feelings and coded or counted acts, read with tables that are already saved. Three kinds of reading are used.

- **A fit against one line** (card TP197, a description). The six unpleasant feelings' answers about what she could do are set against the best account in which one number carries everything: each feeling has its own place and its own spread on one line, and her answer depends on the feeling only through that number. The units print how far the source's table lies from the best such line that a stated search finds, beside tables made from that line. They return no word.
- **The name beyond the needs** (card TP197, a description). How much the feeling's name adds to predicting what she did, beyond the need readings of her text, the rated intensity and the pleasant flag. This is the only reading in this packet that bears on an account with typed needs and one number. It gives an upper bound, because the need readings are a reader model's marks and a name can add by standing in for what the marks missed.
- **Find and confirm** (cards TP198 to TP200). Where no direction can be registered honestly, a pattern is looked for in one half of the people and counts only if the other half repeats it.

**What changed in the making of this packet.** Two things, both found by the packet's checkers. The analyst first built card TP197 on a sign test: two feelings on the same side of a third on one pair of answers and on opposite sides on another. The first checker showed that one number can print that pattern when feelings differ in how widely they spread along it, and that the analyst's trial had not probed that case. The sign patterns are therefore printed as descriptions. The analyst then registered a fit test that gives the line a spread for every feeling. The second checker pointed out that all six rows of the table are already on record, fitted the line to them, and found the fit running to the edge of its settings, where the first routine's sums are not sound. The routine was rewritten and the analyst has fitted the six rows with it (section 3). A figure the analyst has seen cannot be registered afterwards, so the fit is a description: it prints its figures and returns no word.

**What no card here can do.** A fit against one line parts the source from one number of a stated shape. It does not say how many more numbers are needed, and it cannot rule out a single number whose shape differs freely from feeling to feeling: a number that falls in one of five stretches of the line, with the shares of the stretches free for each feeling, reproduces any table exactly.

**Sizing, measured.** This repository has landed 4.8 reports an hour, with one CPU runner on each lane. The packet has 13 units, and two more if the negotiation file carries labels: six on lane B, whose list was empty at the 06:21 Pacific check, and seven on lane W behind the unit in hand and the two TP185 units that amendment II moved up. At the measured rate that is about an hour and a quarter on lane B and about an hour and a half on lane W once its runner is free, side by side. The made tables of card TP197 are the long unit: a made table took about 9 seconds in the analyst's trial, so the 460 tables are about 69 minutes on one core, on top of the rate above. The unit times one table first and prints the projection. Nothing is copied between hosts, no reader lane is touched, and no process is stopped.

**Files.** No bundle. `op_pairs`, `op_diff` and `op_blocks` are in this repository's bundle of 15 December. The analyst's trials are in section 3, and their tables and code are in the pre-flight summary of 16 December.

## 1. Terms

- **Sources.** The first recalled-events source: 6,600 events with the writer's own 22 ratings. The second recalled-events source: seven reports a respondent, one for each feeling, with a coping code from 1 to 5 and four steps of intensity (`INTS`). The negotiations. The talk pages.
- **The six unpleasant feelings** of the second source: fear, anger, sadness, disgust, shame, guilt.
- **Coping codes.** R42-TP185-coping-table took code 1 as powerless and code 5 as able to influence, and its limit stands: the names come from two papers read second hand, and the data confirm only that joy falls on codes 4 and 5. The analyst's memory of the source's codebook gives 2 as escape possible, 3 as pretended nothing happened and 4 as no action necessary. No report binds those three names, and no registered unit here leans on them.
- **The table.** Six rows, one for each unpleasant feeling, and five columns, one for each coping code: the count of reports.
- **A fit k against r.** Rows are a respondent's reports of the six unpleasant feelings whose coping code is k or r. The answer is 1 when the code is k. `op_pairs.run(y, X, respondent, x_names=["fear", "anger", "disgust", "shame", "guilt"], contrasts={"fear_less_anger": {"fear": 1, "anger": -1}, "sadness_less_anger": {"anger": -1}}, linear=False)`, with one indicator column for each feeling but sadness, which is the reference.
- **Simple fit.** A fit with one reading in it. Settings may be held beside it.
- **The ten readings.** The encoder's ten channel readings of a text (`ten`): SEEKING, PLAY, LUST, CARE, SADNESS, RAGE, FEAR, DISGUST, SHAME, PRIDE. A reading with no spread in a source is left out and named.
- **Halves.** This repository's standing rule: the people of a source are sorted by the sha256 of `R42:half:` and their key, and the first half is set against the rest.

## 2. Amendments

- **IN. Order.** Lane B: TP199's units, then TP198's, ahead of nothing else, since its list was empty. Lane W: after the unit in hand, TP185-cal-coping and TP185-coping as amendment II placed them, then TP197's units, then TP200's, then the queue of 15 December. No running process is stopped. Each unit is filed as R42-<unit>.
- **IO. What may be registered.** A word is given only where a made world was run at the source's shape first and passed the unit's rule. A pattern found in one half and confirmed in the other earns a word on the same condition. Everything else is a description and returns no word. This rule is the analyst's.
- **IP. Find and confirm.** The people of a source (respondents, writers, addressees, dialogues) are split by the standing rule for halves. A pattern is found when every one of its legs has an interval that excludes zero in the first half. It is confirmed when every leg has an interval that excludes zero on the same side in the second half. Only confirmed patterns are named in a report.
- Amendment IB stands. Every unit runs on the host that already holds its source and its saved tables. This packet asks for no copy.
- Engine rules stand: no demographic field is read, no remote model is called, no scoring process is started.

## 3. The made worlds and the analyst's trials

### The line, for card TP197

- **The model.** A report of feeling f has a number x: the feeling's place plus its spread times a standard normal draw. Her code is drawn with log odds a(k) + s(k) times x for code k. Fixed: a(4) = s(4) = 0, and anger has place 0 and spread 1. Free: four values of a, four of s, five places and five spreads, 18 in all against the table's 24 free counts.
- **The module.** `tp197_line.py`, printed in full in the pre-flight summary of 16 December and filed beside this packet as `R42_TP197_LINE_MODULE_2026-12-16.py`. The units use it as it stands. `fit_line(C, starts, seed, bounds)` fits a 6 by 5 table of counts, `deviance(theta, C)` is twice the sum, over cells with a count, of the count times the log of the count over its fitted value, `make_codes(theta, has, cell, d, seed)` makes one made set of reports, and `make_counts` tables it. Inside the module the normal is summed over 2,001 points from 8 spreads below the place to 8 above, the gradient is exact, and `L-BFGS-B` runs from each start inside a box: a and s within 30 of zero, places within 10, log spreads within 1.6. Every second start is steep, with its a and s times 8, and the best start is then steepened and refitted for as long as that lowers the loss. The wide box is `(60.0, 10.0, 2.3)`.
- **The source's fit** (unit TP197-line). 60 starts in the default box and 60 in the wide box, seed 0. Printed for each box: the deviance, the 18 values, how many of them sit within .01 of the box, how many starts ended within .05 of the best in log likelihood, and each feeling's part of the deviance. The line of the default box is the fitted line, and its deviance is the source's deviance. The wide box shows how far the figure moves with the box.
- **Made tables** (unit TP197-cal-line). From the fitted line, at the source's shape: `has` is the source's respondents by the six feelings, true where she has a report with a coping code. PLAIN: as the model says. LEVEL: a respondent's level is shared, her draw being one half of her own standard normal draw plus root .75 of the report's, so that every feeling keeps its place and spread. STYLE: PLAIN, with a standard normal draw for each respondent and code added to her log odds in all her reports. HEAVY: the report's draw comes from a t distribution with 5 degrees of freedom, scaled to unit spread. SKEW: it comes from an exponential less 1. TYPED: PLAIN with d added to shame's log odds of code 3, d being .6, 1.5 and 3. PLAIN, LEVEL and STYLE have 100 made sets each, seeds 0 to 99. HEAVY and SKEW have 50 each and TYPED 20 at each d, seeds from 0. Each made table is fitted with six starts, seed 0, in the default box.
- **Printed.** For each cell: the mean, the 95th percentile (numpy's default) and the highest of its deviances; how many of them lie at or above the source's deviance; how many fits ended with a value on the box; and for PLAIN, how many fits ended above the deviance that the fitted line itself has on that made table, which marks a fit that stopped short.

### The analyst's trial of the fit

Made tables only, at 1,096 respondents with one report for each feeling, from two lines the analyst set by hand before fitting the source's table. The interior line has places from minus .5 to 1, spreads from .6 to 1.4 and slopes of at most 1.2. The steep line puts the five codes in five stretches of the line, with slopes of 12 to 24. Each table was fitted with the module, six starts, in the default box. Above PLAIN means above the PLAIN tables of the same line.

| Line | Cell | Typed part | Tables | Mean deviance | 95th percentile | Highest | Above PLAIN's 95th | Above PLAIN's highest | Fits with a value on the box |
|---|---|---|---|---|---|---|---|---|---|
| interior | PLAIN | none | 40 | 5.2 | 9.0 | 11.2 | 2 | 0 | 33 |
| interior | LEVEL | none | 20 | 4.2 | 8.1 | 8.6 | 0 | 0 | 14 |
| interior | STYLE | none | 20 | 4.5 | 8.1 | 13.4 | 1 | 1 | 14 |
| interior | typed part on shame's code 3 | .6 | 15 | 10.8 | 22.4 | 22.8 | 8 | 5 | 15 |
| interior | three typed parts (shame's code 3, fear's code 2, anger's code 5) | .6 | 15 | 35.4 | 51.3 | 53.6 | 15 | 15 | 15 |
| steep | PLAIN | none | 40 | 6.0 | 10.4 | 15.2 | 2 | 0 | 27 |
| steep | LEVEL | none | 20 | 6.8 | 12.7 | 16.0 | 3 | 1 | 13 |
| steep | STYLE | none | 20 | 5.3 | 10.6 | 15.7 | 1 | 1 | 12 |
| steep | typed part on shame's code 3 | .6 | 15 | 10.4 | 17.9 | 20.1 | 8 | 4 | 11 |
| steep | three typed parts (shame's code 3, fear's code 2, anger's code 5) | .6 | 15 | 21.5 | 30.1 | 30.1 | 13 | 11 | 13 |
| steep | three typed parts (shame's code 3, fear's code 2, anger's code 5) | 3 | 15 | 191.1 | 216.9 | 221.6 | 15 | 15 | 15 |

What the trial says. With one line in the table and nothing typed, the 80 PLAIN tables gave a mean deviance of 5.2 on the interior line and 6.0 on the steep one, with a highest of 15.2. The 80 LEVEL and STYLE tables gave means from 4.2 to 6.8 with a highest of 16.0, and 3 of them lay above the highest PLAIN table of their line. So a respondent's own level and her own style of answering did not make one line look like much more than one. No PLAIN fit ended above the deviance that the making line has on its own table, so none stopped short of that mark. Refitting 10 PLAIN tables of each line from 18 starts lowered the deviance by .15 on average on the interior line, 1.48 at most, and by nothing on the steep line. In 60 of the 80 PLAIN fits at least one value ended on the box, so a value on the box is common even when the making line lies well inside it. A typed part of .6 on shame's code 3 put 8 of 15 tables above the PLAIN tables' 95th percentile on the interior line and 8 of 15 on the steep one. Three typed parts of .6 put 15 of 15 and 11 of 15 above the highest PLAIN table, and three parts of 3 on the steep line gave a mean deviance of 191. A made table took about 9 seconds with four fits running side by side.

**The six rows on record, fitted by the analyst with the module.** The table has 6,343 reports with a code. With 60 starts in the default box the best line leaves a deviance of 80.7, with 2 of its 18 values on the box (the slope of code 1 and guilt's spread) and 7 of the 60 starts within .05 of the best. In the wide box it leaves 80.4, with the same values on the box. Four more seeds of 60 starts in the default box and two more in the wide box found nothing lower. In the trial above, the 160 tables made from one line had a highest deviance of 16.0. Fear carries 47.4 of the default box's deviance and anger 26.6; the other four feelings carry 6.6 together. The cells more than two standard errors from the fitted line are fear on code 1 (above); fear on code 2 (above); fear on code 4 (below); fear on code 5 (below); anger on code 2 (below); anger on code 3 (above). These are point figures from a table on record, in which respondents are shared across rows. The made tables of TP197-cal-line give the comparison at the source's shape.

**The first routine.** An earlier routine summed the normal over 40 points inside a narrower box. Its trial on 270 made tables from the interior line is in the pre-flight summary. It is not the routine the units use: where slopes are steep a sum over 40 points no longer follows the model, and on the six rows on record it gave the packet's second checker 50.9, and 29.3 in a wider box, where the fine sum has found no line below 80.4.

### The analyst's trial of the sign patterns

Two trials of the two patterns that TP197-signs prints. Trial 1 used places and code slopes set by hand. Trial 2 used the best line through the counts on record for fear, anger and sadness, with no spread on the line, the other three places set by hand (disgust .2, shame .7, guilt .6), and two cells in which feelings differ in spread. In both, a planted cell adds a typed part of the size shown to fear's log odds of code 2 or to shame's log odds of code 3.

| Trial | Cell | Typed part | Sets | Fear pattern printed | Shame pattern printed |
|---|---|---|---|---|---|
| 1 | nothing | none | 100 | 0 | 0 |
| 1 | nothing, respondents differ | none | 100 | 0 | 0 |
| 1 | one line | none | 100 | 0 | 0 |
| 1 | typed part on fear's code 2 | .6 | 20 | 5 | 0 |
| 1 | typed part on fear's code 2 | .9 | 20 | 12 | 0 |
| 1 | typed part on fear's code 2 | 1.3 | 20 | 14 | 0 |
| 1 | typed part on shame's code 3 | .5 | 20 | 0 | 2 |
| 1 | typed part on shame's code 3 | .8 | 20 | 0 | 6 |
| 1 | typed part on shame's code 3 | 1.2 | 20 | 0 | 9 |
| 2 | nothing | none | 100 | 0 | 0 |
| 2 | nothing, respondents differ | none | 100 | 0 | 0 |
| 2 | one line | none | 100 | 0 | 0 |
| 2 | one line, spreads .7 and 1.3 | none | 100 | 0 | 0 |
| 2 | one line, spreads .4 and 1.6 | none | 100 | 0 | 0 |
| 2 | typed part on fear's code 2 | .5 | 20 | 0 | 0 |
| 2 | typed part on fear's code 2 | .8 | 20 | 0 | 0 |
| 2 | typed part on fear's code 2 | 1.2 | 20 | 0 | 0 |
| 2 | typed part on shame's code 3 | .5 | 20 | 0 | 0 |
| 2 | typed part on shame's code 3 | .8 | 20 | 0 | 0 |
| 2 | typed part on shame's code 3 | 1.2 | 20 | 0 | 0 |

What these trials say, and what they do not. In 800 made sets with one line or nothing in them, neither pattern printed once. That zero is weak. With equal spreads a single line cannot print either pattern but by chance, so the 600 sets without a spread difference could hardly have printed it. The 200 sets of the two spread cells used one choice of spreads on a line where one leg of each pattern fails for other reasons. The packet's checker then searched lines with unequal spreads, found some that carry each pattern, and made sets from one of them: the fear pattern printed in 29 of 30. Those figures are the checker's and the analyst did not rerun them. Power was low as well: in trial 1 a typed part of 1.3 was seen in 14 of 20 sets for fear and one of 1.2 in 9 of 20 for shame, and in trial 2 none was seen. One more figure, a point figure and not a test because the three rows share respondents: the best line with no spread through the 15 counts on record for fear, anger and sadness leaves a deviance of 80.4 on 3 degrees of freedom. With a spread for each feeling that three-row table is fitted almost exactly, which is why the fit needs all six feelings. The code of trial 1 was not kept; trial 2's is in the pre-flight summary.

### For card TP199

`TP199-cal`, at the talk pages' shape: the source's addressees with their counts of capped edges, split by the standing rule for halves.

- Each incoming message has a badness b, a standard normal draw. The readings SADNESS, RAGE, FEAR, DISGUST and SHAME, or those of the five that TP199-count kept, are b times .8, .7, .6, .5 and .4, each plus a standard normal part of its own. `length` is .3 times b plus a standard normal draw, and `sender_admin` is 1 for one message in ten, at random. The addressee answers with log odds: the source's overall log odds of an answer, plus her own level (a normal draw with spread 1), plus beta times b, plus typed parts. The made fits hold `length` and `sender_admin` as the real fits do.
- Cells without a typed part, 100 made sets each: NOTHING (beta 0); ONE with beta minus .3; ONE with beta .3. Cells with one, 20 made sets each: TWO at t = .1, .2 and .4 with beta 0, and at t = .4 with beta .3, where the own part of SADNESS adds t times itself to the log odds and the own part of RAGE takes t times itself away.
- Pass: a confirmed pair in fewer than two of 100 made sets in each cell without a typed part, and the planted pair confirmed in at least 16 of 20 at some t with beta 0, which is printed as the smallest typed part the card can see.
- The analyst trialled this structure today for the diary sheet, with two feelings and no split: simple fits printed a false crossing in none of 240 made diaries with one number or nothing in them, and a fit holding both feelings printed one in 3 of 40. With five readings and two halves the count is this calibration's to find.

## 4. Cards

### TP197. What she could do about it, by feeling (second recalled-events source, lane W)

- **Claim.** The book's entries on what a channel does. FEAR: "watch, freeze, flee, fight by distance". RAGE: "push until it stops". SADNESS: "protest, then hiding; calling for someone." SHAME: "shrink, look down or away, go quiet, stop contesting". The analyst's reading of them: feelings differ in kind in what she says she could do, and not only in how far along one line of badness they lie.
- **What is already seen, and by whom.** All six rows of the table are on record (R42-TP185-coping-table). The line has been fitted to them twice: by the packet's second checker with the first routine, and by the analyst with the module (section 3). So the source's deviance is seen, and nothing in this card is registered. What nobody has seen is the tables made from the fitted line at the source's shape. R42-TP185-coping, registered on 15 December, stays as it is and is not replaced.
- **Ask.**
  - *TP197-line*, a description: the source's fit of section 3. Its first lines print the table, the count of reports with a coping code for each feeling, and the time the fit took.
  - *TP197-cal-line*, a description: the made tables of section 3, set against the source's deviance. It times one made table first and prints the projection for all 460. If the projection passes three hours on the lane, every cell is halved and the report says so.
  - *TP197-signs*, a description. The two patterns of the analyst's trial, each with its four legs and their intervals. Fear pattern: in the fit 1 against 5, `fear_less_anger` and `sadness_less_anger` both above zero; in the fit 2 against 1, `fear_less_anger` above zero and `sadness_less_anger` below. Shame pattern: in the fit 1 against 5, `anger` and `shame` both below zero; in the fit 3 against 5, `anger` below zero and `shame` above. Beside them: in how many of the 100 PLAIN made sets of TP197-cal-line, remade as reports by `make_codes` from the same seeds, all four legs of each pattern held.
  - *TP197-table*, a description: for each of the ten pairs of codes, the fit k against r with its five coefficients against sadness and their intervals.
  - *TP197-name*, a description. Rows are the reports of the six unpleasant feelings. The answer is the coping code as five yes or no columns. `op_blocks.run(Y, blocks, respondent, ["need", "intensity", "pleasant"], [("feeling_after_need", [], ["feeling"])], n_folds=5, ridge=1.0, B=500, n_shuffle=50, seed=0)`, where `need` is the block of need readings R42-TP175-event used, `intensity` is three columns for the steps of `INTS` above the lowest, `pleasant` is the source's pleasant flag, and `feeling` is five indicator columns with sadness left out. Printed: the step's `mean_gain` with its interval, and its `shuffles`, which count the shuffled copies whose own interval lay above zero.
- **Reading.** No unit of this card returns a word. *TP197-cal-line* closes with one plain sentence: how many of the 300 made deviances of PLAIN, LEVEL and STYLE lie at or above the source's deviance, and which feelings carry most of the source's.
- **Limit.** The source's deviance belongs to the best line a search found inside a box. It is an upper bound on how far the table lies from one line, and where values sit on the box it moves with the box, so both boxes are printed. The table was on record and had been fitted before this card was written. The line is one number that is normal in shape for every feeling and that moves the log odds of her answer in a straight line. A single number that bends those odds, or whose shape differs freely from feeling to feeling, is not ruled out, and HEAVY and SKEW show only two other shapes. A coping code is her own later account of what she could do, not an act observed. The feeling was assigned by the questionnaire, one report for each, so a row also carries the kind of event she chose to recall for that feeling. An account with typed needs and one number expects rows that differ in kind as well, so this card does not part the theory from it. For *TP197-name*: the need readings are a reader model's marks of her text, so the name's gain beyond them is an upper bound on what a channel adds beyond needs, and the name also carries what kind of event she chose to recall.
- **Print.** That feelings differ in what people say they could do about an event is the ground of appraisal accounts of emotion. No search was made for these forms. They are not called new.
- **Units.** TP197-line, TP197-cal-line, TP197-signs, TP197-table, TP197-name.

### TP199. Which kind of message gets an answer (talk pages, lane B)

- **Claim.** The analyst's reading, with no line of the book behind it: if the kind of a hit matters beyond how bad it is, two kinds of unpleasant incoming message should move the addressee's answering in opposite directions. One badness on which both kinds load the same way cannot do that.
- **Data.** The 90,905 eligible reply edges of TP79, capped at 30 for an addressee by a shuffle with seed 0. The answer is the outcome TP79 calls *Answer from the addressee*. The readings are the ten of the incoming message from Q61. Five of them are taken as unpleasant by name: SADNESS, RAGE, FEAR, DISGUST and SHAME. The SHAME reading was a constant column on the first recalled-events source (R42-TP188); where it is constant here it is left out and four remain.
- **Ask.**
  - *TP199-count*, a binding: whether Q61 holds the ten readings for the talk pages; addressees with at least two capped edges whose answers differ, and their edges; which of the ten readings have no spread; and, among edges whose incoming message has a reading of unpleasantness in Q80 or Q81, the rank correlation of each of the five with it. Each of the five whose correlation is not above zero is left out before any half is read, and named; if fewer than two remain, the card closes with that line. It prints no figure that involves the answer but the counts above. If Q61 holds the messages' vectors and not the ten readings, the readings are rebuilt from the vectors with the encoder's saved heads, as R42-TP188-build did, which is arithmetic on saved tables. If it holds neither, the card closes with that line. No reading pass is run.
  - *TP199-cal*: the made world of section 3.
  - *TP199-find* and *TP199-confirm*, registered under amendment IP, on the two halves of addressees. For each of the ten readings, a simple fit `op_pairs.run(answer, X, addressee, x_names=[reading, "length", "sender_admin"], linear=False)`, where `length` is the log of the incoming message's count of words and `sender_admin` is the sender's administrator mark. A pair of the unpleasant readings is found when, in the first half, their intervals on answering lie on opposite sides of zero. It is confirmed when the same holds, with the same signs, in the second half. The other five readings are printed and enter no pair.
  - *TP199-rage*, a description: the ten simple fits with the answer the outcome TP79 calls *High-RAGE reply*, among edges that were answered.
- **Reading.** **More than one number, confirmed** when at least one pair is confirmed and the calibration passed; else could not say. Never missed.
- **Limit.** The readings are a model's scores of a text, with no human label, and five are called unpleasant by their names. The message's kind is the sender's, and what the addressee felt is not seen. A kind of message can go with a sort of exchange that gets answers for other reasons, a question for one. A single number on which two readings load in opposite directions would print a pair, and so would two general states in the messages; TP199-count's check of each reading against unpleasantness is made without the held columns.
- **Print.** No search was made. Not called new.
- **Units.** TP199-count, TP199-cal, TP199-find, TP199-confirm, TP199-rage.

### TP198. The negotiations (lane B, after R42-TP198-bind)

- **Ask.**
  - *TP198-walk*, a description, if the binding counts at least 50 dialogues in which someone walked away: `op_diff.run(z, label, "no deal", "deal", dialogue, names=...)`, where each row is one speaker with three turns or more, `z` holds the mean of each of the ten readings (Q62) over her turns but her last two, and `label` says how the dialogue ended. Printed: the standardised difference for each reading with its interval. The operator's count of shuffles is not read, because both speakers of a dialogue share the label.
  - *TP198-cal* and *TP198-next*, only if the binding found labels for what each turn does, registered under amendment IP on the two halves of dialogues: the maker of TP199-cal at this source's shape, then, for each label that at least a twentieth of turns carry, simple fits inside a speaker of whether her next turn carries it on each of SADNESS, RAGE, FEAR, DISGUST and SHAME of her current turn, `op_pairs.run(next_has_label, X, speaker, cluster=dialogue, x_names=[reading, "turn"], linear=False)`, where `turn` is the turn's number in the dialogue. A pair is found and confirmed as in card TP199, for one label at a time.
- **Reading.** *TP198-walk*: none. *TP198-next*: more than one number, confirmed, or could not say.
- **Limit.** Walking away is an act, and a rare one. Two speakers share a dialogue and each answers the other, so what her readings go with may be what the other speaker did. The readings are a model's scores.
- **Print.** No search was made. Not called new.
- **Units.** TP198-walk, and TP198-cal with TP198-next if labels are held.

### TP200. What the writer says it took, by feeling (first recalled-events source, lane W)

- **Ask.** *TP200-find* and *TP200-confirm*, descriptions on the two halves of writers. For each of anger, fear, shame, disgust and guilt against sadness: `op_diff.run(z, feeling, <feeling>, "sadness", writer, names=["unpleasantness", "urgency", "effort", "attention", "not_consider", "accept_conseq"])`. A pattern is two feelings and two ratings, such that the two feelings lie on the same side of sadness on one rating and on opposite sides on the other, every interval excluding zero. Printed: patterns found in the first half, those that repeat in the second, and the full table of differences.
- **Reading.** None. No made world was run for this form, so under amendment IO a pattern that repeats is printed and earns no word.
- **Limit.** The ratings are the writer's own, made after the event, and R42-TP174-pairs has already met on differences of this kind. A pattern of this sort can come from one number when feelings differ in spread, as section 3 says of the sign patterns.
- **Print.** Appraisal accounts of emotion have held since the 1980s that feelings differ on several rated dimensions. No search was made. Not called new.
- **Units.** TP200-find, TP200-confirm.

### Not run again

- **Onlookers against the writer.** R42-TP176-writer and R42-TP176-readers are on record: the writer's own ratings kept 10 of 22 leads and the five onlookers' mean kept 9 of 22.
- **How many dimensions the writer's ratings hold.** TP37-ratings is on record: eight dimensions brought the held-out loss within one standard error of the best fit, on the 6,600 reports.
- **Replies by the sender's rank.** TP79 is on record: none of the six differences between ranks cleared both dealt controls.

## 5. Opens when

| Unit | Waits on | Opens if |
|---|---|---|
| TP197-line and the units after it | R42-TP197-bind | the coping code is held for the six unpleasant feelings; the unit's own first lines print the count for each |
| TP197-name | R42-TP197-bind | the need readings R42-TP175-event used are held on lane W's host |
| TP199's other units | R42-TP199-count | Q61 holds the ten readings or the vectors, and 2,000 addressees have capped edges whose answers differ |
| TP198-walk | R42-TP198-bind | 50 dialogues in which someone walked away, and Q62 beside the file |
| TP198-cal, TP198-next | R42-TP198-bind | labels for what a turn does are held |
| TP200 | R42-TP197-bind, part 0, the inventory | the first source's file of the writers' ratings is held on lane W's host; if the other host holds it, the two units run there |

Nothing here waits on another party.

## 6. Order and what to drop

Lane B: TP199-count, TP199-cal, TP199-find, TP199-confirm, TP199-rage, then TP198-walk, then TP198-cal and TP198-next if they open. Lane W, after the unit in hand: TP185-cal-coping, TP185-coping, then TP197-line, TP197-cal-line, TP197-signs, TP197-table, TP197-name, then TP200-find and TP200-confirm, then the queue of 15 December.

If the day runs short, drop from the end of each lane: TP200, TP197-name, TP198. Cards TP197 and TP199 are not dropped.

## 7. Guesses before data (the analyst's, not the curator's)

- TP197-cal-line: the source's deviance is seen (section 3), and the analyst expects every made deviance to lie far under it. How the fits behave on tables made at the edge of the box is not known.
- TP197-name: a gain above zero. By itself it says nothing either way, since noisy marks would give one.
- TP199: could not say is the likeliest word.

## 8. The return

Each report is committed as it lands, with its card's limit sentence. The first return after this packet carries a status table of every unit here: landed, running, runnable, closed by support, or waiting on a binding. No name of a person outside the project, and no machine, network or storage name, appears in any report.

## 9. Limits

- Every card reads what a person wrote or coded afterwards, or a model's score of a text. No card watches an act as it happens, except a walk-away and an answer on a talk page.
- The readings of the book in card TP197 are the analyst's. The curator has not ruled on them.
- The only words of this packet are card TP199's, and card TP198's if its file carries labels. No word here parts the theory from an account with typed needs and one number. TP197-name bears on that account, as an upper bound and without a word.

## 10. Where each line of the commission went

The curator passed on a second model's commission of 16 December and asked the analyst to work it out and improve on it. He has not ruled on its contents.

| The commission's line | Here |
|---|---|
| Coping by need tags and appraisals beyond pleasantness | TP197. The commission named the first recalled-events source for the coping codes; they are on the second. Need tags beyond the feeling are on record (R42-TP175-event, met). The name beyond the tags is TP197-name. R42-TP185-coping stays moved up |
| Negotiations, the next move after a turn | TP198, open only if the file carries labels; a walk-away is read as a description |
| Talk pages: reply, appeal or dropout, and the sender's rank | TP199 for the answer. The rank contrast is on record (TP79) |
| Onlookers and the writer's one number | Not run again (R42-TP176). TP200 reads the writer's own ratings by feeling, as a description |
| Reduced-rank maps from needs to ratings and codes | Not run again (TP37-ratings) |
