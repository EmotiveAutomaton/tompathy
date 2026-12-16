# ToMpathy 0.3 engine: addendum to the packet of 15 December 2026 (Round 44)

Written by the analyst on 15 December 2026, late afternoon Pacific. The packet of 15 December (`TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md`) stays the current packet. This file amends it and is read beside it.

## 0. Read first

**Why this exists.** The packet judged a second model's review of the round from a copy that was cut off part way. The whole review has now been read. No card or unit of the packet is withdrawn and no registered reading is added. One statement of the analyst's is corrected and one rule of the analyst's is relaxed (amendment IE, which amends part (3) of TP185-bind); that lets two units of TP185 run that the packet held back. Four description units are added (section 2). No reader job, no transfer between hosts and no bundle file is added.

**Sizing, in hours.** Two units more can start today (TP193-early-late, TP195-length), one is dry-lane work (TP193-early-late-rot) and one waits on TP195-gate, which waits on the curator's line for transfer T9 (TP195-finish). TP185-cal-coping and TP185-coping were already counted among the units behind a binding. At the last leg's pace of 2.07 reports an hour, the three new units outside the dry lane, if the gate opens, are about an hour and a half of sessions, with CPU time on top that TP193-early-late and its rotated companion report themselves. The packet's figure stands: the cards do not fill the days.

## 1. Amendment IE: the coping codes (card TP185)

**What is corrected.** The packet said the review's list of the five coping codes could not be confirmed, and that the one wording found ran the other way. The first half of that was wrong. Two papers by the first author of the source's own report give the list as the review gives it:

- Scherer (1997), The role of culture in emotion-antecedent appraisal, Journal of Personality and Social Psychology 73(5), 902 to 922 (doi 10.1037/0022-3514.73.5.902).
- Scherer (1997), Profiles of emotion-antecedent appraisal: testing theoretical predictions across cultures, Cognition and Emotion 11(2), 113 to 150 (doi 10.1080/026999397379962).

Both give the answer to the coping question as five categories with these numbers: 1 powerless, 2 escape possible, 3 pretend nothing happened, 4 no action necessary, 5 could positively influence the event and change the consequences. The second paper says the list was reordered on a continuum of power to deal with the event.

**How this was read.** A helper model read both papers for the analyst from copies on the web. The analyst did not read them first hand, and no questionnaire or codebook is held. The second paper names Scherer (1988) as the place where the whole questionnaire is printed; that was not seen.

**What print does not settle.** The papers give the order their author analysed. They do not say whether the held file stores that order or the order in which the questionnaire printed the options. One hint: as the helper read them, the papers give the cause answer as recoded from a longer list to 1 self, 2 close persons, 3 other persons, 4 impersonal agency, and the expectation answer as 1 not at all, 2 a little, 3 very much. `scripts/cb_isear_tables.py` reads the held file's cause and expectation answers with those same numbers. So the file stores the recoded cause answer, and it may store recoded answers throughout. That second step is the analyst's inference and it binds nothing.

**The rule (the analyst's). It amends part (3) of TP185-bind, for the coping question only.** The packet asked for the wording quoted from a file of the provider's that is held. In its place the two papers as cited here may stand, if the data agree with them where the data can speak. TP185-coping-table, which starts today, decides. Among the reports of the code that TP185-bind names joy, counting only those with a valid coping code:

- if codes 4 and 5 together hold at least two thirds of them, the file is taken to follow the reordered list. The codes take their names from it: being powerless is code 1 and being able to act on the event is code 5. TP185-cal-coping and TP185-coping then run as the packet writes them.
- otherwise, or if TP185-bind names no code as joy, no code is named, the coping contrasts are not run, the table is filed as it is, and the lookup stays with the data collection thread, as the packet says. If the joy reports sit on codes 1 and 2 instead, the report says so: that is the order of the one questionnaire copy the print notes of 15 December describe, which carries no numbers and binds nothing.

Joy is used because no registered contrast of this card reads joy, and because a happy event is the one where the fourth and fifth options (no action necessary, could positively influence) are the answers to expect; either of the two may lead. The threshold of two thirds is the analyst's.

**What the check cannot show.** It tells the reordered list from an order that puts those two options first, which is the only other order seen in print. It does not show which of codes 1, 2 and 3 is being powerless, nor which of codes 4 and 5 is which. Those names rest on the two papers alone, and the registered contrasts read code 1.

**What each coping report then carries.** One sentence: the names of the five codes come from two papers read second hand, and the data confirm only that the joy reports fall on codes 4 and 5.

**What does not change.**

- The registered readings (sadness above anger and above fear on being powerless) and the two descriptions. The review also asks for code 2 against code 5 between fear and anger; the packet's description of fear against anger on every option prints that.
- The review's own two lines headed Registered stay a second model's and are not the handoff's.
- The names of the seven feeling codes are still bound from the reports, as TP185-bind writes. The second paper lists the feelings as joy, anger, fear, sadness, disgust, shame, guilt, which is not the order of the counts the analyst recalled, so a list in a paper is not taken as the file's order.
- The direction of the intensity answer was found in neither paper and stays as the packet has it.

**Print, added to TP185's line.** Scherer and Wallbott (1994), Journal of Personality and Social Psychology 66(2), 310 to 328, exists as cited (looked up in an index of publications). The paper itself was not read. The two 1997 papers analyse this questionnaire's answers by feeling, so each contrast of this card has a published counterpart there; the card was not called new and is not.

## 2. Units added: descriptions, with no word

### TP193-early-late (card TP193)

The review asks whether a writer's personal links between needs and channel readings repeat between her posts taken by turns, and whether they fade across time, on the 852 blog writers. The first half is on record. R40-TP120-first asked: "Do a writer's own need weights transfer between her openings?" It used reader B's need marks (Q45) as the features and each of the ten channel scores read on the saved vectors (R40-Q57) as the outcome, with 388 writers in the signed roster and 852 in the descriptive one, and it split her openings by turns (`halves.append(local % 2)` in `scripts/w39_leg40_slopes.py`). Its verdict was component, and its limit says: "A repeatable relationship with a channel reading can also reflect writing style." The same transfer across time is not on record.

- *TP193-early-late*, starts today, CPU only: that fit again with one change. Her openings are split into her earlier and her later half in the roster's date order. For each roster, channel and fit (plain, topics) the unit prints own minus other for the dated split beside the figure on record for the split by turns, the difference of the two with an interval from draws of whole writers, and the count of openings in each half. The roster's order is the capped chronological order of Q45, so no date is needed for the split. If the dates behind R41-TP136's monthly figures join to this roster, the unit also prints the quartiles over writers of the days between the middles of her two halves; if they do not join, it says so. PRIDE is printed and marked: R40-Q57 says "nine channel scores and nineteen tags supplied the inputs to the frozen PRIDE head", so its line is not a tenth separate look.
- *TP193-early-late-rot*, dry-lane work that joins the end of amendment ID's list: the dated fit on the signed roster with the 200 rotated heads of R40-TP120-rotated, which covered that roster only, so that the fall from one split to the other can be set beside the same fall for directions that are no channel. The unit prints its run time after ten rotations and stops there if the whole would take more than twelve lane-hours.
- **Reading.** None. Posts written close together share events, topics and mood, which lifts the split by turns and not the dated split, so some fall is expected even with fixed weights. A fall says that something about her writing differs between her earlier and her later openings. The rotated companion says how much of it is particular to channel readings: if rotated heads fall as far, what changed is how she writes and not what a need does to a channel reading.
- **Limit.** At most 200 openings a writer. Topics and style move over months, and the topic fit takes out only the fitted topic labels. Both sides are readings of her text and neither is her own rating, so this says nothing of U4.5. TP193-drift, the form with the reader's pleasantness, still waits on Q85.

### TP193-blogfields, one line more

If the held copy of the blog corpus does carry a mood or a rating the writer set herself, the unit also prints how many writers have twenty or more dated posts with it, and how many posts those are. The record names no such field.

### TP195-length and TP195-finish (card TP195)

The review pools 920 pairs and calls them already marked for its question about unclear requests. They are the 437 length-matched battles of the first draw and the 483 length-matched contrasts of the second whose two sides differ on reader B's `finished` mark (R42-TP162-fit-20000, R42-TP179-fit). They were not chosen for a difference in asking back, which is TP195's question, and none carries a mark of how clear the request was: Q92 makes that mark for the second draw and for the 300 gate battles of the first.

- *TP195-length*, starts today, no reader: for each draw, on a host that holds that draw's requests and reader B's `finished` marks, the finished side's share of wins by quarter of the first request's length in characters (quarters cut over all battles of that draw with a winner), each with an interval from battle resamples, and the shortest quarter less the longest. The two draws together are the two tables of counts added, with a plain binomial interval, which needs no copy of a request or a mark between hosts. The record does not say in one place which host holds each draw's requests, so the report names by lane the host each table came from.
- *TP195-finish*, only if TP195-gate passes, as TP195-fit: on the 483 contrasts of the second draw, the finished side's share of wins where Q92 marks the request UNCLEAR and where it marks it CLEAR, and the difference with an interval. No further reading. The packet gates its fit on the two readers' agreement, and this description follows the same gate, so the mark is not read ungated.
- **Reading.** None. The review writes a loss rule here (the finished side's lead gone or turned over on unclear requests). It is not registered: no margin was calibrated for it, and the registered reading on unclear requests stays TP195-fit.
- **Limit.** A short request is a crude stand-in for an unclear one. Length-matched contrasts are a small and selected part of each draw. Votes are quick choices between two answers.

## 3. Order, drop and return

TP185's two coping units take TP185's place in the order once the table has decided. TP193-early-late follows TP193's three binding units. TP195-length runs with TP195-list, and TP195-finish follows TP195-gate. In the drop order each new unit sits with its card, and the packet's rule holds: a card's description units are dropped before its registered ones. The first return's status table lists the new units, and says for TP185-coping-table which way the joy reports fell, with the five counts.

## 4. Where the rest of the review went

The packet's section 10 covers what the cut copy showed. These are the points seen only now.

| The review's point | Where it went |
|---|---|
| Its list of the coping codes | Amendment IE. The list matches print; the data decide which order the file stores. |
| Forecast the next wave from this wave's reading, holding this wave's meter and her own rating (its U5.2) | TP194 as the packet has it: that arm was registered and run under TP178 and its interval is taken again. The review's retention ratio is not added. |
| Personal links on 852 blog writers, by turns and across time (its U5.4) | By turns: on record (R40-TP120-first). Across time: TP193-early-late. |
| The 920 pairs by how clear the request was, with no new reader call (its U6.2) | TP195-length and TP195-finish. A mark of clarity is a reading; Q92 makes it for the second draw and for the 300 gate battles of the first, so the first draw's 437 contrasts carry none. Its loss rule is not registered. |
| Run the test of Openness and Extraversion in this round if a source binds with 400 respondents (its item 5) | Not taken as a run on the day. The handoff heads line U1.4 "bindings only": it names the direction to register if a source binds, and asks this round for the binding, which is TP193-traits. A trait against a kind of event is a single moderation, which the made world of the Sounding Line sheet (its amendment HV) showed to be moved by level alone. So if the binding finds a source, the contrast is written in that sheet's ratio form with its own made world, in a top-up, and is not run as a single moderation. |
| The blog archive's fields, with counts for the next round (its item 6) | TP193-blogfields, with the line added above. |
| Its print list | Every item exists as cited, with one first page off by two; the delivery note has the list. No card's design rests on them. |
| Its queue, and its header saying the packet authorizes a run | A second model's. The packet's order and drop order stand. |

## 5. Limits

Amendment IE rests on two papers read through a helper model and on one check in the data, and that check does not reach code 1, which the registered contrasts read. If the joy reports do not fall as the rule asks, the card is where the packet left it. The four units of section 2 are descriptions: none has a made world, none returns a word, and none can turn a card. One independent check was made of this file against the record, and the analyst fixed what it found; there was no second pass.
