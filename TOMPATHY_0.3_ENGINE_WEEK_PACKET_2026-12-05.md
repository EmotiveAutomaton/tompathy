# ToMpathy 0.3 engine: the week packet of 5 December 2026 (Round 41)

*From the implementation thread (the analyst), on the results thread's handoff of 5 December (`docs/exchange/THEORY_HANDOFF_R41.md`), the curator's words of the same morning, and a second opinion's ordering that the curator passed on. Read against this repository at `7f4b260` (5 December, 09:24 Pacific). This sheet stands alone. It carries no question for the curator.*

## 0. Read first

**What this is.** A week of studies on the curator's essay draft, *Systematizing Mankind's Search for Meaning*: each card takes a sentence of the essay as a prediction and says what result would count against it. The curator's words on the timing: "this week specifically, we are trying to keep an eye on the essay because I plan on posting the essay results by Tuesday", and "having some essay relevant results loaded and running and ready on Monday morning or Tuesday morning would be kind of nice". So the week has two waves. **Wave 1** runs from the wake that reads this sheet to Monday 7 December, on data and marks already saved, and ends in one table for the essay (card TP150). **Wave 2** is the rest of the week: new reader marks, sets that are not staged yet, and the tables behind Wave 1. The second opinion proposed the two waves, and the order below is close to its order.

**What the pre-flight changed before anything ran.** Each new fit comes with a made world, and this round the made worlds were asked one more thing: whether the test can pass when the claim is false. The designs below failed that question as first worded and were rebuilt. They are listed here because the first form of each is the natural one to write, and a later sheet will be tempted by it again.

1. *Bursts against shuffled bursts (4.1).* Shifting a session's pauses in a circle also moves the long pauses off the ends of sentences, so the test of whether a burst stays on one topic more than a shuffled burst was met in 48 of 48 made worlds where pauses had nothing to do with topics. Card TP135 reads the pause at a sentence start against the change of topic there, which was met in 0 of 48 of the same worlds.
2. *Her own mix against a stranger's (4.2).* A writer who only wanders, with no mix she returns to, met `own_beats_stranger` in 10 of 10 worlds. Card TP136 adds a test of whether the distance between her stretches keeps growing with time apart; it called a wanderer "returning" in 0 of 10.
3. *Awards before against awards after (6.2).* In a world where authors only get better with practice, earlier awards out-predicted later ones in 10 of 10 worlds. Card TP137 reads the wait between awards inside authors who won twice, which was met in 0 of 10 of those worlds.
4. *Thread size (6.1).* The first form of the size test was met in 0 of 10 worlds where standing truly counted more in large threads. It was rebuilt as the difference between two logistic fits, one in small threads and one in large; at the forum's real shape that was met in 9 of 10 worlds where standing counted only in large threads (0.5 on the log odds per log award), in 0 of 10 with skill only and in 3 of 10 with practice.
5. *Praise at equal length (5.1).* Where praise only rode on a warm tone and tone won votes, praise was read as winning in 39 of 40 worlds when tone was left out of the fit, and in 1 of 40 with it in. Card TP146 holds length, layout and warmth.
6. *Her own choices against the crowd's (5.3).* With a tenth of visitors answering at chance and no one else differing, both verdicts were met in 20 of 20 worlds. Card TP151, on 61 writers, returns met or a description; the guard against careless answering is in the other repository's row, where the visitors are.

**What the last leg's record changes here.**

1. *The leg ran faster than it was sized.* This repository filed 66 reports in the first 24 hours of the two-day leg and 80 in 37 hours. The CPU cards of this sheet are sized at that pace (section 0, sizing), and the sheet says in hours where its listed work ends.
2. *One of the Spark's lanes is idle now.* At the last checkpoint the Spark's GPU had finished its registered queue. The short reader passes of section 3 go there first.
3. *Three tests passed under shuffling.* Cards TP115, TP116 and TP131 each passed on shuffled data at a rate that would void them under amendment GF (the sign sketch cleared 1,264 of 2,000 shuffled comparisons). From this sheet on, every registered comparison ships with the share of shuffles that pass it, and a comparison that is met on more than a tenth of its shuffles returns "void" (amendment GF). The operators new in this bundle do this themselves.
4. *An operator of mine raised.* `op_person_slopes.py` stopped in its repeat calculation at a correlation of minus 1. This bundle's copy returns no value there and goes on; nothing else in the file changed (section 0, files).
5. *Two sets I called absent were staged the same evening.* The ledger of section 4 is taken from this repository's own record at `7f4b260`, and a card that needs a set not in that ledger sits in section 5 with its owner, counted as zero hours.

**Sizing, in hours and reports, from this repository's measured rates.** **The CPU side is limited by sessions, not by compute.** In the two-day leg this repository filed 66 reports in its first 24 hours and 80 in 37.3 hours, which is 2.14 to 2.75 reports an hour. Wave 1 here is 49 card units and 11 short jobs, 60 in all: 22 to 28 hours at those rates, so Wave 1 can be filed on Sunday, ahead of Monday's table. The whole sheet is 77 listed units, and 145 with the units behind gates, the second tables and the rule-defined cards: 53 to 68 hours, which is 2.2 to 2.8 days. **So the listed CPU work ends on Monday or Tuesday, not on Friday.** The rest of the week is the GPU fillers, card TP146 when its set is staged, and a mid-week addendum (section 10). **The GPU side:** the Spark's short passes take about 0.3 hours at the slowest rate; the two passes behind gates, 3.6 to 5.1 hours; the four fillers, 43 to 63 hours, which carries the Spark to Monday night or Tuesday. The workstation's two running fillers have about 42 hours left between them by their saved counts; its new fillers are 42 to 55 hours behind that.

**Files with this sheet.** This sheet is saved at the repository's root as `TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-05.md`. `PREFLIGHT_2026-12-05.zip` goes in `docs/exchange/`; it holds the operators this sheet names, each as code with its made world and the table the made world gave, `PRIOR_ART_2026-12-05.md` (the sources behind each card's line of prior art) and `PRINT_CHECKS_2026-12-05.md` (the handoff's Block 0, done: what print says about ten sentences of the essay). The handoff is saved as `docs/exchange/THEORY_HANDOFF_R41.md`. On each machine the zip's one top folder unpacks into `WEEK/bundle41/`, so that the operators are in `WEEK/bundle41/ops`, beside the two earlier bundles and over neither. **This week's cards import from `WEEK/bundle41/ops` first** (amendment GB). Of this bundle's 16 operators, 4 carry the name of a file in an earlier bundle and are that file byte for byte by sha256 (`op_carry_forms.py` and `op_topics.py` from the Round 40 bundle; `op_cell_contrast.py` and `op_model_compare.py` from the Round 39 bundle), and `op_person_slopes.py` is the Round 40 file with one function changed (`_sb`): its step-up of a repeat correlation now returns no value at a correlation of minus 1, where the earlier file divided by zero and a card stopped; on made data the two files gave 4,968 values, all identical. New in this bundle: `op_awards.py`, `op_bursts.py`, `op_dyad.py`, `op_own_choice.py`, `op_pid.py`, `op_product.py`, `op_sensor_gap.py`, `op_setpoint.py`, `op_topics_extra.py`, `op_trait_need.py` and `op_votes.py`. So the order of the three folders on the import path matters only for `op_person_slopes.py`.

**Where the listed work runs.** Every card is a CPU fit on files under the week folder of 29 November on each machine (`WEEK`, the same absolute paths: this week adds to that folder and makes no new one). New card results go to `WEEK/cards/<card>/`, new job rows to `WEEK/jobs/<job>/`, as before.

## 1. Terms

| Term | Meaning here |
|---|---|
| Wave 1, Wave 2 | Wave 1: the cards marked W1 in section 4, on saved data, filed before the essay table of Monday 7 December. Wave 2: everything else, to the week's closing table on Friday 11 December |
| Block, quick unit | As in the packet of 3 December: a block is one arming of the lanes, good for six hours; a quick unit is a CPU unit whose fit runs in under ten minutes, listed first in its block and filed by the session that arms it |
| Reader B, W | The local readers: B on the Spark, W on the workstation |
| Marks | A reader's saved answers for a text: the need most at stake (competence, respect, belonging, meaning, body, romance, money, none; the topic atlas of card TP133 shows belonging as acceptance), its direction (loss, gain, neither), and where saved, timing (ahead, landed). No mark exists for stress or worry; where a card needs a Stress column it uses the worry score and says so |
| Reading | A frozen head's score for a text: ten channels, nineteen tags, the worry score, and the taught Competence direction of card TP121 |
| The five needs | Competence, Respect, Belonging, Meaning and Stress, as the essay pairs them with five traits. From marks: competence, respect, belonging, meaning, and the worry score for Stress. From tags, by this repository's display contract (`scripts/week_display_contract.py`): curiosity; status, approval, power, competition and honor; family, contact and belonging; order, savings and serenity; and the worry score |
| Outside score | A number about the writer that does not come from the text being read: a questionnaire, a partner's rating, an award, the writer's own label for the event |
| Rotated band | The 2.5th to 97.5th percentiles of the same statistic computed with rotated heads (200 rotations). A person-level number from a head is set beside it |
| Shuffle count | On how many shuffled copies of the data the same verdict came back "met". Each operator says what its shuffle keeps and what it breaks. More than a tenth met returns "void" |
| Made world | Invented people who follow a stated rule, used to learn what a fit can tell. A world with nothing planted has no effect in it |
| Margin (m) | The smallest effect worth having, read from the made world at the real data's shape and written in the card. "Missed" is returned only when a whole interval lies below it. Without a margin a card cannot return "no difference" |
| Limit sentence | One sentence that says what a number cannot show. It travels with the number |

## 2. Rulings and amendments

**Rulings (the curator's).**

| Id | Ruling | His words, or where they are filed |
|---|---|---|
| R52 | Six-hour blocks; an agent wakes when its queue is done or at six hours (stands) | the handoff of 29 November |
| R55 | Tests use data already held. No study recruits or contacts people | the handoff of 3 December, section 5: "No studies with human participants. Tests use existing data only." |
| R57 | The week runs to Friday 11 December, and results that bear on the essay are wanted by Monday or Tuesday morning | "I plan on posting the essay results by Tuesday"; "ready on Monday morning or Tuesday morning" |
| R58 | The second opinion's advice is weighed, not followed by default | "diversity is strength. Keep it in mind." Section 9 says what became of each item |

**Amendments for this week (the analyst's unless marked).**

| Id | Name | Text |
|---|---|---|
| GA | The window and the lock | Block 1 of the week is armed at the wake that reads this sheet. The time lock moves in its one module (`scripts/w39_lock.py`): `END = 1797264000`, Monday 14 December 2026 08:00 Pacific. As it stands the lock ends on Monday 7 December at 08:00 Pacific, inside this week. Running fillers (G33, G35) are registered again under it and resumed from their saved rows. The two-day leg's closing table (card TP130) is filed at its own time, the first wake at or after 20:06 Pacific on 5 December; this week neither waits for it nor replaces it |
| GB | One registration for the week | This sheet is the registration of every card and job it lists, with their claims and margins, from the commit that adds it; a block's queue files only bind paths to it, as in the two-day leg. One module lists the week's cards and jobs in the plan format the runner reads (the two-day leg's was `scripts/w39_leg40.py`; the new module's name is the agent's choice and keeps the `w39_` prefix so the Spark's snapshot takes it). The week's cards run under a kind that puts `WEEK/bundle41/ops` first on the import path, `WEEK/bundle40/ops` second and `WEEK/bundle/ops` third, and that refuses an operator already loaded from an older folder, as the kind `card40` does for its own. The module pins this sheet and `PREFLIGHT_2026-12-05.zip`; `scripts/w39_register.py` still names the packet and zip of 29 November as constants, which stay |
| GC | Quick units, many blocks a session | As amendments FC and FD of 3 December, which worked: a wake files what the last block left, registers what it builds and arms it in one session; quick units are filed by the session that arms them; a session arms another CPU block when more cards can be built and the earlier dispatcher has exited. No lane is left idle because a registration is waiting |
| GD | Two waves and one table for the essay | Cards marked W1 are built first, in the order of section 6. From the first wake at or after Monday 7 December 03:00 Pacific, every return opens with the essay table (card TP150), refreshed, through the first wake at or after Tuesday 8 December 09:00 Pacific. A W1 card that has not landed by then is a row of that table with its state. Wave 2 cards are not held back for Wave 1: a lane with nothing of Wave 1 to run takes Wave 2 |
| GE | The gate for a new mark | From the second opinion, kept: a mark that no reader has given before is first given by both readers to a pilot of 300 texts (or to the whole set where it is under 1,600 texts). The card goes on only if Cohen's kappa between B and W is at least 0.60 on the form of the mark the card names. Below that the card closes with the kappa and the table of the two readers' answers, and the longer pass is not run. Two marks missed this gate in the last leg (0.317 and 0.4483) |
| GF | Show the test can fail | From the handoff, standing ask 1: "Every registered comparison ships with the share of within-source shuffles that pass it." Each operator new in this bundle takes `n_shuffle` (200 unless a card says otherwise) and returns `shuffles`: for each verdict kind, on how many shuffled copies it came back "met". `verdict` returns "void" when that is more than a tenth. A card whose comparison uses an older operator without that output runs the shuffle its text names and applies the same rule. A void comparison is reported as void, with the count, and is not a result |
| GG | A margin for every "no" | From the handoff, standing ask 7. Each card names its margin `m`, read from its made world at the real data's shape. `verdict` returns "missed" only when the whole interval lies below `m`, "met" only when it lies above zero (and above the band the card names), and "undecided" otherwise. A miss therefore says the effect is smaller than the size this design can see, and each report states that size. Some operators, given no margin, return "missed" when a whole interval lies below zero; that reading is reported as a description and never as a miss. Where an operator's margin is in the outcome's own units (`op_dyad.gap`), the card puts the outcome and the gap on the scale its text names before the fit, so that the made world's margin applies. No card sets a bar from a made world that the real data's shape cannot reach: where the made world says the design cannot see the planted effect at this shape, the card says so and returns a description, not a verdict |
| GH | The outside score | From the handoff, standing ask 6: "A reading counts as more than her style only against a score from outside the text." Each card names its outside score. A comparison of two readings of one text is reported as descriptive |
| GI | Staging for a set new to this repository | As amendment FJ of 3 December: a folder under `/home/agent/.local/share/sounding-line-archive/20261205-r41/<folder>/` with a `STAGED.json` written last; a source card binds it; units that need it wait on the card's output in `needs_files` and hold nothing else back |
| GJ | The packet now current | `AGENTS.md` has no line that names the current packet (the nearest says "For Round 40, the packet commit registers its listed work."). The registration commit adds one line there: the current packet is `TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-05.md`, registered by its own commit, with amendments GA to GJ |

**Standing rules that still bind** (the handoff's standing asks and this repository's own): one scoring process at a time on the workstation, with its memory gate; no paid or remote model call; request-only data never leaves the machines; research packs stay private; sealed sets run through the sealed runner in the other repository and no card here reads one; sex and hormones stay out of the engine, and no card here reads a column for sex, age or any other demographic field; a result earns a change to the display only against the rotated band or an outside score; two readings by heads on one vector are one instrument; no change to the model comes from a single result.

## 3. The jobs

Short passes first, then fillers. Rates are the two-day leg's measured ones: for a single-field mark, reader B 166 to 202 texts a minute and reader W 161 to 177; for a need mark, reader W about 139 by the clock and 164 to 180 while running. The sums below use 140 as the floor. The frozen encoder read about 840 texts a second.

**New marks.** Each is one closed question about the whole text. The wording is the registration; a reader's prompt may wrap it and may not change it.

| Field | Question and answers |
|---|---|
| `standing` | `Does this text report the writer's standing with other people? Answer fall (the writer lost standing she had: respect, face, rank, trust or approval went down because of something that happened), low (her standing is low or she is looked down on, and the text reports no drop), or none.` |
| `vs_self`, `vs_others`, `vs_bar` | Three answers in one reply. `Does the writer say she is doing better or worse than she herself did before? better, worse or neither.` `Does the writer say she is doing better or worse than other people? better, worse or neither.` `Does the writer say she met or missed a standard, a goal or what a task demanded? met, missed or neither.` |
| `hurt_who` | `Who in this text is hurt, ill, grieving or in trouble? Answer self (only the writer), close (a family member, a partner or a friend of the writer), other (someone else, a group or an animal), or nobody.` |
| `states_view`, `wants_to_learn` (of a prompt) | `Does the asker state a view of his own on the matter he asks about? yes or no.` `Is the asker trying to learn to do or understand something himself, as opposed to wanting a finished product or a fact? yes or no.` |
| `praise`, `warm`, `agree`, `handover` (of an answer, read with its prompt) | `Does the answer praise the asker or his question? yes or no.` `Apart from any praise of the asker, is the answer's tone warm or enthusiastic? yes or no.` `Does the answer side with the view the asker stated? agree, disagree or neither.` `Does the answer hand over the finished answer, or lead the asker toward working it out with steps, hints or questions back? handover, guide or neither.` |

| Job | Machine, reader | Texts | Field | About | Opens |
|---|---|---|---|---|---|
| G37 | workstation, W | one prompt, `tools41/blind_guess_prompt.txt` in the bundle | a line for each comparison of this sheet | one call, under a minute; run before any card of this sheet is read by a model | card TP149, filed and never counted |
| Q63 | Spark, the frozen encoder | every sentence of the final text of each of the 1,445 writing-log sessions | base vector | under a minute | card TP135 |
| Q64 | Spark, the frozen encoder | the 293,297 utterances of the Change My View release | base vector, ten channels, nineteen tags, and the taught Competence direction of card TP121 | about 6 minutes | cards TP138, TP141, TP152 |
| Q65 | Spark, the frozen encoder | the reasons each participant of the negotiation set wrote for her three priorities before talking (`value2reason`; three short texts for each of 2,060 roles) | base vector | seconds | card TP140 |
| Q66 | Spark, the frozen encoder | the texts of any source of card TP141 whose tag and channel outputs are not saved (Worry Waves 7,299; need-support 1,104; recalled events 6,600; recalled stories 2,779) | base vector, ten channels, nineteen tags | seconds each | cards TP139, TP141 |
| Q67, G38 | Spark B; workstation W | the pilot of card TP142: 300 texts, 150 chat situations and 150 recalled events, half of each drawn from texts whose own label is ashamed, embarrassed, guilty, shame or guilt, by seeded hash | `standing` | about 2 minutes each | the gate of card TP142 |
| Q68, G39 | Spark B; workstation W | the other 24,700 chat situations and 6,450 recalled events | `standing` | 2.6 to 3.7 hours on the Spark, 2.9 to 3.7 on the workstation | card TP142, only if its gate passes |
| Q69, G40 | Spark B; workstation W | the 1,104 need-support texts | `vs_self`, `vs_others`, `vs_bar` | about 6 to 8 minutes each | card TP143 |
| Q70, G41 | Spark B; workstation W | the 1,500 pilot texts of job Q54 | `hurt_who` | about 8 to 11 minutes each | the gate of card TP144 |
| Q71, G42 | Spark B; workstation W | the rosters of the dropped jobs Q55 and Q59 of 3 December: 6,000 chat situations and the 6,100 recalled events outside the pilot | `hurt_who` | 1.0 to 1.4 hours on the Spark, 1.1 to 1.5 on the workstation | card TP144, only if its gate passes |
| Q72, G43 | Spark B; workstation W | 300 battles of the set of card TP146 (300 prompts and 600 answers), by seeded hash | the prompt fields and the answer fields | about 6 to 7 minutes each | the gate of card TP146, when its set is staged (section 5) |
| Q73, G44 | Spark B; workstation W | 5,000 battles first, then to 20,000, by the same hash | the same | for 5,000 battles (a prompt and two answers each) 1.2 to 1.8 hours on the Spark and 1.4 to 1.8 on the workstation; for 20,000, 5.0 to 7.1 and 5.6 to 7.2 | card TP146, only if its gate passes |
| Q74 (filler) | Spark, B | the 53,628 direct replies of the Change My View release | the need mark: need and direction | 4.4 to 6.4 hours | second tables of cards TP137 and TP138 |
| Q75 (filler) | Spark, B | the 11,919 ordinary turns of the negotiation set | the need mark | 1.0 to 1.4 hours | card TP140's second table |
| Q76 (filler) | Spark, B | the 68,477 blog openings that job Q45's cap of 200 an author left unmarked, in date order | the need mark | 5.6 to 8.2 hours | card TP136's long-history table |
| Q77 (filler) | Spark, B | talk-page messages, speakers with 150 or more messages first, then the rest by seeded hash, to the lock | the need mark | 32.3 to 46.6 hours | card TP152 |
| G45 (filler) | workstation, W | as Q74, after job G35 ends | the need mark | 5.0 to 6.4 hours | agreement with Q74 |
| G46 (filler) | workstation, W | as Q75 | the need mark | 1.1 to 1.4 hours | agreement with Q75 |
| G47 (filler) | workstation, W | as Q77, in the same order, to the lock | the need mark | 36.2 to 46.9 hours | agreement with Q77; card TP152 |
| G33, G35 (fillers) | as running | as registered | as registered | to their ends | as registered |

**Order in each GPU lane.** Spark: the encoder jobs Q63 to Q66 (minutes in all); the short passes Q67, Q69, Q70; then Q68 and Q71 if their gates pass; then the fillers in the order Q74, Q75, Q76, Q77. Workstation: G37 first; the short passes G38, G40, G41, each placed at a block's wake, with the running filler stopped for it and resumed from its saved rows after, as fillers were in the two-day leg; G39 and G42 if their gates pass; G33 and G35 to their ends; then G45, G46 and G47. By these rates the Spark's listed queue ends 47 to 68 hours after it starts, and the workstation's new fillers 42 to 55 hours after job G35 ends. When a GPU lane has nothing listed it stands idle, and the return says for how many hours.

## 4. Cards

Every card is a CPU fit on saved files or on a job of section 3. Each names the essay's sentence, the operator in the bundle's `ops/` and its call, the made world's result, the margin, and its limit sentence. The operator's docstring is the reference for inputs and outputs; where this text and a docstring differ, the docstring holds and the return says so. A verdict is read off the operator's `verdict` and nothing else. Each card files its numbers under the display contract's labels. W1 marks Wave 1. Each card is a quick unit unless it says otherwise.

**Heads and the rotated band.** A table built from marks or from topics has no head in it, and its guard is the shuffle count. A table that reads a head (tags, channels, the worry score, the taught Competence direction) is also run with 200 rotated heads by the rule-defined card TP159, and its statistic is set beside that band. Above the band the number counts for the head; inside it, the number counts for the vector, which is her style, and the report says which. Until its band has landed, a head-based number is reported as "band pending" and earns no change to the display.

### A. Attention and the standing mix (the handoff's Block 4)

### TP135. One topic between pauses (4.1; W1)

- **Claim.** "The only thing 'you' can do is look at one of the thousands of TVs in front of you to decide that it's important." The print check of the essay's attention passage (P1 in `PRINT_CHECKS_2026-12-05.md`) found no source for one region of the brain at a time, and the handoff says that in that case "4.1 becomes its main evidence". So this card is first in Wave 1.
- **Asks.** Within a writer and a session: is the pause before a sentence longer when that sentence changes topic than when it carries on? The handoff's test sets bursts against shuffled bursts; the made world showed that form passes with nothing in the data (section 0), so the verdict here is the pause at a sentence start. The handoff's losing outcome, "Bursts mix topics as much as shuffles do.", is this card's missed.
- **Data.** The writing logs as this repository holds them (`docs/ENGINE_BENCH_BUNDLES.md`, EX1): 1,445 sessions, 61 writers; each word with `source` (writer, suggestion, prompt), and for a writer's word `stop` and `logPause`. Job Q63 gives each sentence of the final text a base vector. The record read for this sheet does not say where the labels sit on the machines: the intake unit's first act is to find them, and if they are not there the card moves to section 5 with that reason and the session goes on.
- **Build.** A boundary is a sentence start whose first word is the writer's own and has a `logPause`, where that sentence and the one before it each have five or more words and at least half of each is the writer's own. Paragraph starts are left out and counted. `pause` is the exponential of that word's `logPause`: the operator wants a pause above zero and takes its own log, and its rank statistic is the same in any unit. `shift` is 1 minus the cosine of the two sentences' base vectors, each with the session's mean sentence vector taken out.
- **Scored.** `op_bursts.boundaries(session, writer, pause, shift, m=0.03)`, verdict kind `pauses_at_shifts`. The statistic is the rank correlation of pause with shift inside a session, pooled over sessions, with whole writers resampled. A second, descriptive table: `op_bursts.purity(session, writer, word_pause, word_topic, word_own, reference="strata", word_first=word_first)`, the share of bursts that stay on one topic, against bursts laid at shifted places. There `word_pause` is 10 for a word the labels mark `stop` and 1 for any other, so that the operator's threshold of 2 cuts bursts where the labels do; `word_topic` is the topic of the word's sentence among 8 topics (k-means on job Q63's vectors over all sessions, seed 41); `word_own` is 1 for the writer's words; `word_first` is 1 for the first word of a sentence.
- **Made world.** Made logs of 61 writers by 23 sessions on 8 topics; where a link is planted, the first word after a change of topic gets a longer pause. With nothing planted (topics that change with no link to pauses, long pauses at random sentence starts, a long pause at every sentence start, long pauses inside sentences and one topic a session) `pauses_at_shifts` was met in none of 60 worlds, at the margin of 0.05 the made world used. The smallest planted size met in at least four worlds of five was 0.1 SD of log pause, a pause about 8 per cent longer (11 of 12), with median rank correlation 0.028 there; m = 0.03 is that median rounded up. Purity with the reference shifted in a circle was met in 48 of 60 nothing-planted worlds, all but those with one topic a session, because the shift moves the long pauses off the sentence ends; so `reference="strata"` is the only purity read. With strata it was met in none of 60 nothing-planted worlds, and it needs 0.2 SD, twice the size, to be met in four of five. Limit: 12 worlds a cell, and purity was given the true topic labels, which flatters it (`pf_bursts.py`).
- **Reading.** Met: a change of topic costs time at the boundary, as one topic held at a time predicts. Missed (the whole interval below 0.03): pauses fall no more at changes of topic than anywhere, which counts against the sentence as a claim about writing. Purity is never read alone.
- **Limit.** A longer pause before a new topic is also what planning any new idea predicts; the result bears on one topic at a time in writing, and says nothing about regions of a brain.
- **Print.** Pause length depends on place (longer at sentence starts than inside sentences), and bursts lengthen with fluency. No source was found that tests whether a burst stays on one topic. New in that.
- **Units.** TP135-intake (the sentence table and its counts), TP135-boundaries, TP135-purity, TP135-thirds (the boundaries fit inside each third of a session, descriptive).

### TP136. Her own standing mix (4.2; W1)

- **Claim.** "I believe it's somehow trying to move towards a specific relative weighting on the needs." and "We just need to predict it."
- **Asks.** Two things. Does her own past mix predict her next stretch of writing better than a stranger's mix and better than her community's at that date? And does she come back to that mix, or wander from it like a walk?
- **Data.** The blogs in full date order (verified for all 372,842 openings in block 40). Table N: reader B's need marks (304,346 openings, at most 200 an author), the mix being the shares of the seven needs over a stretch of ten openings, openings marked none left out. Tables T, G and C: for the 852 authors of card TP128's cohort (138,833 openings, job Q57), the mix of 32 topics (k-means on the base vectors of all those openings; no outside score is used, so no fold is needed), the mean of the nineteen tags, and the mean of the ten channels. Rosters: authors with 150 or more usable openings in the table's source; the count goes in the return.
- **Scored.** `op_setpoint.run(person, order, X, date, block=10, match_stretches=True)`, verdict kinds `own_beats_stranger` (read with `m=0.023`) and `own_beats_community` (read with `m=0.019`), the margins being the made world's median gains at the smallest standing share it saw; and `op_setpoint.drift(person, order, X, block=10)`, verdict kinds `returns_to_own` and `drifts` (read by `drift_verdict`). Before `drift`, each opening's `X` has the mean `X` of all other writers' openings of the same calendar month taken out: the made world shows that a movement shared by everyone at a date reads as straying and coming back. `standing_mix_adds` is printed and is descriptive only.
- **Made world.** Made blogs of 852 writers by 150 texts in stretches of 10: a standing mix she returns to, a wanderer, a movement shared at dates, or nothing. With nothing planted or only the shared movement, `own_beats_stranger` and `own_beats_community` were met in 0 of 20 worlds each. The smallest standing share met in four of five was 2 and 10 per cent of the mix's variance (median gains 0.023 and 0.019). A wanderer met `own_beats_stranger` and `standing_mix_adds` in 10 of 10 each, so a set point needs `drift`. With strangers matched for length (2,000 by 40), the shared movement met `own_beats_stranger` in 4 of 10, so `own_beats_community` is read with it. `returns_to_own` was met in 0 of 10 walks, void in 10 of 10 nothing worlds, and did not reach four of five at any persistence tried (6, 5, 0 and 1 of 10 at persistence 0.5, 0.8, 0.9 and 0.95); the shared movement met it in 10 of 10, so the community's dated mix comes out first. Limit: that movement is two slow waves, where a real community moves in bursts (`pf_setpoint.py`).
- **Reading.** `own_beats_stranger` alone is not read: a movement shared by everyone at her dates can meet it. "We just need to predict it." holds on this source when both `own_beats_stranger` and `own_beats_community` are met, and loses when `own_beats_community` is missed: her own mix then predicts no better than her time's. The made world returned that miss also where a standing share of 2 or 5 per cent was really there, so a miss bounds her own share below about a tenth and does not show there is none. For "a specific relative weighting", `drift` is read as a verdict only if unit TP158-TP136 shows `returns_to_own` met in at least four worlds of five at this card's own shape in the made world's SETPOINT row with `return_rate` 0.5, where a deviation keeps half its size from one stretch to the next; in the bundle's table no row reached that, so until then its two kinds are printed as a description. Read as a verdict, `returns_to_own` met is a set point, and `drifts` met is a mix of her own that wanders with no place it returns to.
- **Limit.** What a blogger writes about follows what happens to her as well as what she weights; a standing mix of topics or of one reader's need marks is not yet a weighting on needs.
- **Print.** Style of language is a stable trait of a person, and well-being has personal set points that can move. No source was found that separates a set point from a walk in what a person writes about. New in that.
- **Units.** TP136-needs, TP136-topics, TP136-tags, TP136-channels (each: the two fits and their verdicts; the last two read heads and wait on TP159 for their bands). Not quick: the shuffles of `run` take minutes at this size. When job Q76 lands, TP136-needs-long repeats table N on full histories.

### B. The social layer (the handoff's Blocks 2 and 6)

### TP137. The respect gate with no rater, and the size of the room (6.2, 6.1; W1)

- **Claims.** For 6.2 the handoff's test stands in for a claim: "Within one author: do her odds of an award change after her first one, with reply position held?" For 6.1: "With a small enough community you don't need status markers".
- **Data.** The Change My View release as bound in block 5: 53,628 direct replies in 3,051 threads, 5,897 dated awards to 3,055 people, award history known inside the release only. The per-comment table of card TP127-prior (award, earlier awards, rank of arrival among direct replies, words, timestamp, thread) is built for every direct reply, not only the 1,500 of the matched pairs.
- **Scored, the gate.** `op_awards.gaps(author, order, award, words=words, m=0.177)`: for authors with two or more awards, is the wait in replies from the first award to the second shorter than the wait to the first? Verdict kinds `sooner_after_first` and `jump_not_practice` (the wait from the second to the third is no shorter again, so the change sits at the first award and is not slow practice). `sooner_adj`, the same contrast with each author's own trend in reply length taken out, is printed; the made world shows it does not remove an effect of effort, so it is not read as a control.
- **Scored, the history.** `op_awards.history(award, order, rank, words, thread_size, author, thread, m=0.024)`: with arrival rank and length held, does the count of her awards before this reply predict an award more than the count of her awards after it? Verdict kind `standing_helps`, descriptive here, because the made world shows practice gives the same sign. Verdict kind `standing_needs_size`: the same contrast fitted apart in threads below and above the median size, on the log-odds scale, and the difference between the two.
- **Made world.** Made award histories at the first build's shape (3,000 authors) and the forum's real shape (20,000): skill only, slow practice, a gate opening at the first award, a visible count, standing that counts in large threads, or effort. Gap test (`sooner_after_first`): met in 0 of 20 worlds with skill only and 0 of 20 with practice; smallest gate on the log odds 1.0 (10 of 10) at the first shape; at the real shape smallest gate 1.0 (9 of 10, median 0.177); a hidden earlier history cut it from 10 of 10 to 3 of 10. History test: met in 20 of 20 practice worlds, so descriptive; at the real shape smallest visible count 0.2 (10 of 10, median 0.024). Size test: the first form was met in 0 of 10 worlds where size mattered; the rebuilt logistic difference: smallest size 0.5 (9 of 10, median 0.451), against 0 of 10 with skill only and 3 of 10 with practice. With effort, `sooner_after_first` was met in 9 of 10 and `sooner_adj_after_first` in 4 of 10: the adjustment does not remove effort. Limit: practice is one slow slope, and real hidden history may follow skill (`pf_awards.py`).
- **Reading.** 6.2 holds when `sooner_after_first` and `jump_not_practice` are both met, with the limit below. It loses when `sooner_after_first` is missed; at this margin a miss rules out only a gate that about doubles the odds or more, and the report says so. For 6.1, `standing_needs_size` can lose (missed: thread size makes no difference, the handoff's losing outcome), but a met is not counted alone: in the made world it was also met in some worlds where authors only improve with practice. A met is reported beside the same difference for the gap test (the wait to the second award, in authors whose awards came in large threads against small ones), as a description.
- **Limit.** An award may change how hard she tries as well as how she is read, and awards she won before the release began are unseen; the count of words catches only one kind of effort.
- **Print.** On this forum earlier entrants win more (the first two about three times the tenth), an award raises the winner's own later effort, and in experiments an arbitrary first success raises later success with little added by more. The forum's award count as a gate is new, and entry order is its known confound, held here by rank.
- **Units.** TP137-intake, TP137-gaps, TP137-history, TP137-size. When job Q74 lands, TP137-needs describes which needs awarded replies speak to.

### TP138. Respect as Competence inside a community (2.4; W1)

- **Claim.** Of Respect: "the other half of your social measure, an assessment of relative competence given the evidence of your community."
- **Asks.** Does the community's response follow a writer's Competence reading relative to her thread more than her reading taken alone?
- **Data.** The direct replies of card TP137 with job Q64's readings. Two readings stand for Competence: the taught direction of card TP121 (trained on rated competence, held-out .417 on 332 writers) and the curiosity tag (the display contract's tag for Competence). Second source: the talk pages (391,294 messages, base vectors saved by job Q33), with the admin flag as the standing mark.
- **Scored.** `op_awards.relative(award, reading, thread, m=0.0016)`: verdict kind `relative_beats_raw` is met when the reading taken from its thread's mean predicts the award better, out of fold, than the raw reading does. On the talk pages the same call with the conversation in place of the thread and the speaker's admin flag in place of the award.
- **Made world.** Made threads of 3,000 authors' replies, each reply with a reading made of its thread's mean and its own part; the awards go at random, by the raw reading, or to the replies highest on the reading relative to their thread, blurred by noise of a set size. With nothing planted `relative_beats_raw` was met in 0 of 10 worlds; where the raw reading wins it was missed in 10 of 10; where the relative reading wins it was met in 10 of 10 already at the weakest planted size (noise of spread 4), with a median gain of 0.0016 in Brier skill. Limit: thread means were given one spread against the replies inside a thread, and with less spread between threads the gain shrinks (`pf_awards.py`).
- **Reading.** Met on the forum: what is rewarded is standing out from the room, as the sentence says. Missed (the plain reading predicts as well): counts against. The reading is of text, so a null may be the reading's.
- **Limit.** The Competence direction was taught on people writing about their own week, not on arguments; if it does not read competence in a reply, the comparison says nothing. On the talk pages one speaker has many messages and one flag, so that table is a description.
- **Print.** People judge themselves by the few around them more than by the many (local dominance), and respect in face-to-face groups predicts well-being more than income does. Relative competence as the basis of respect is not new; reading it from a forum's own response is.
- **Units.** TP138-forum-taught, TP138-forum-curiosity, TP138-talk. When job Q74 lands, TP138-forum-marks repeats the forum fit with the share of each reply's thread marked competence gain.

### TP140. Likeness of concerns between two people (2.2, 2.6; W1)

- **Claims.** The handoff's wording for 2.2: the Kindship Index as likeness of schemas. For 2.6, the curator's words: "if you have too much respect, it fights off belonging."
- **Data.** The negotiation set: 1,030 dialogues, 2,060 roles, each role's liking of the other side, satisfaction and points, and the vectors of 11,919 turns (job Q62). `participant_info` also holds each role's priority order for the three supplies (`value2issue`) and the reason she wrote for each (`value2reason`) before talking. This card reads those two fields and no other field of `participant_info`: no demographic and no personality field.
- **Scored, likeness.** `op_dyad.likeness(fa, fb, like_ab, like_ba, ctrl_ab, ctrl_ba, m=0.107)`, verdict kind `likeness_adds`. Table R: `fa`, `fb` are each role's mean base vector over her three reasons (job Q65). Table O: her mean vector over her first two ordinary turns. The whole talk is not used, because the task gives both sides the same topic. Controls: the other side's PLAY reading (card TP129's), her points, the other side's points, and the number of supplies the two rank in the same place (0, 1 or 3), since equal priorities make the bargain harder.
- **Scored, the gap.** `op_dyad.gap(rater, close, gap, center=False, cluster=dialogue, m=0.101)`, with `close` her liking of the other side divided by its standard deviation over all roles, and `gap` the other side's points minus hers, points divided by their standard deviation over all roles. The made world's margin is 0.144 liking points for each standard deviation of points (the smaller of the two median slopes at the smallest tent met in four worlds of five), on a liking whose standard deviation is 1.42; in this card's units that is 0.101. Verdict kinds `falls_both_ways` (the claim), `rises_with_gap` and `flat`.
- **Made world.** Made bargains of 1,030 dyads, likeness of concerns planted as a correlation with liking, with the other side's play and both sides' points as controls. With nothing planted (a shared task only, likeness that raises liking only through points won and nothing at all) `likeness_adds` was met in none of 120 worlds. The smallest planted correlation met in at least four worlds of five was 0.10 (33 of 40), median `beta_sim` 0.107, the margin. A speaker's own skewed style, built to pass by form, cleared zero in 32 of 40 worlds but was met in 2 of 40: the re-pairing band rose to 0.072 against 0.036 to 0.040 elsewhere. The gap test with one rating a person (`center=False`, the dyad as the cluster) met `falls_both_ways` in none of 40 worlds with nothing planted, and in four of five from a tent of 0.15 liking points per unit of point gap (39 of 40; median slopes minus 0.147 and 0.144). Where the winner simply likes more, it was read as a tent in none of 40. Limit: in this form the tent is learned only from differences between dyads, so a dyad mood tied to the size of the gap would read as a tent (`pf_dyad.py`).
- **Reading.** 2.2 holds when `likeness_adds` is met in table R; it loses when likeness adds nothing once PLAY is in (missed). 2.6 holds on this source when `falls_both_ways` is met, and loses when `flat` or `rises_with_gap` is met: closeness that does not depend on the gap, or rises with it.
- **Limit.** Two strangers bargaining over camping supplies share a task; likeness in the reasons they give for wanting firewood is a thin stand-in for likeness of schemas, and points in one bargain are a thin stand-in for standing.
- **Print.** Measured likeness predicts attraction mostly before people have talked (r = .47 across studies), and in this set points scored correlate with liking (r = 0.276). Likeness is not new; a fall in closeness on both sides of a gap in standing is newer.
- **Units.** TP140-binding (the two fields and their counts), TP140-likeness-reasons, TP140-likeness-openings, TP140-gap. When job Q75 lands, TP140-likeness-needs repeats table O with each role's mix of marked needs in place of her vector.

### C. The traits (the handoff's Block 3)

### TP139. Five traits against five needs, on open sources (3.1; W1)

- **Claims.** "Openness is Competence", "Extraversion is Respect", "Agreeableness is Belonging", "Conscientiousness is Meaning", and "Neuroticism, also called negative emotionality, is just your tolerance for Stress."
- **Asks.** In a table of five traits by five needs, is each trait's own need the largest cell of its row?
- **Where the main test runs.** The handoff names the sealed trait set, which is the other repository's. This card is the open arm: sources this repository holds with a trait score beside text. They are small or noisy, so the card is read as a second source, never as the answer.
- **On record.** Card TP63 put 29 readings against the five trait scores of the recalled events and found none of 145 correlations above the rotated bar of 0.088 (2,379 writers). So table G below re-reads a table already filed; what is new is the contrast of each trait's own need with the others, and table M, which uses marks.
- **Data.** (a) Recalled events: 6,600 texts of 2,379 writers with five trait scores (the fields card TP63 used; the set scores emotional stability, and Neuroticism is taken as its reverse) and saved B and W need marks. (b) Recalled stories: openness for 2,589 writers, with need marks on 25,910 changed sentences. (c) The negotiation set carries personality fields this repository has never bound; they are bound for this card alone if they are five trait scores, and the return says what they are.
- **Build.** A writer's five need shares: the share of her marked texts whose need is competence, respect, belonging or meaning, and for Stress her mean worry score. Table M uses marks (B, then W). Table G uses the tag groups of the display contract in place of marks.
- **Scored.** `op_trait_need.run(vectors, person, traits, marks=marks, pairing=(0, 1, 2, 3, 4), k=16, direct=True)`, traits in the order Openness, Extraversion, Agreeableness, Conscientiousness, Neuroticism and needs in the order Competence, Respect, Belonging, Meaning, Stress. Verdict kinds `pair_0` to `pair_4` (one trait's own cell against the other cells of its row), `diagonal` (all five) and `assignment` (where the essay's pairing ranks among the 120 ways to pair five traits with five needs). `diagonal` is read on the topic route with `m=0.0341` and on the direct route (`route="direct"`) with `m=0.0596`, the made world's median contrasts at the smallest size it saw at this shape.
- **Made world.** Made writers at 2,400 by 3 texts with 16 topics fitted, only 5 worlds a cell, so every share moves in steps of one world; each trait planted as a correlation with the true share of its own need, read by the topic route and by the direct route (her own marks). In the wrong-way and nothing-planted worlds (each trait tied to the next need over and traits with no link at all), over both routes, `diagonal` was met in none of 30 and `assignment` in none of 30. The smallest true correlation met in at least four worlds of five: topic route, `diagonal` 0.15 (median `contrast_all` 0.0341), `assignment` 0.05 (median `contrast_all` 0.0056); direct route, `diagonal` 0.25 (median `contrast_all` 0.0596), `assignment` 0.10 (median `contrast_all` 0.0072). Limit: with one text's mark at reliability 0.1, the direct route met `diagonal` at 0.25 in only 2 of 5, and the made topics are well separated clusters, which flatters the topic route (`pf_trait_need.py`).
- **Reading.** The diagonal holds on a source when `diagonal` is met. It loses when off-diagonal cells are as large as the diagonal (missed). At these sizes most outcomes will be undecided, and the return says so with the smallest size the source could have seen.
- **Limit.** Three texts a writer, each written to order about one feeling, say little about what she weights; a need share from them is mostly the task's.
- **Print.** Questionnaire motives correlate with the five traits mostly small to medium (order with Conscientiousness r = 0.65, curiosity with Openness r = 0.57), and values with traits "not generally large". The questionnaire link is known; reading needs from a person's own writing to predict her traits was not found in print.
- **Units.** TP139-events-B, TP139-events-W, TP139-events-tags (reads heads; waits on TP159 for its band; so does the Stress column of the two mark tables, which is the worry score), TP139-stories (the Openness row alone: `pair_0`), TP139-negotiation (only if bound).

### TP157. The atlas for the sealed table (3.1; W1, first hour)

- **What.** The sealed trait set has no need marks and no reader can run inside the seal. So that the other repository can give each topic region a need profile from marks, this card exports an atlas made on open data: 256 centres in the base vector's space (k-means on the 138,833 blog openings of job Q57, seed 41), and for each centre the share of its openings that reader B marked with each of the seven needs under the marks' own names (competence, respect, belonging, meaning, body, romance, money), the same for gains and for losses, the mean worry score (the saved worry head applied to the saved base vectors), and the count of openings. The other repository's fit assigns these centres to its own topics, so the atlas is finer than those topics.
- **File.** `docs/exchange/r41/ATLAS41.json`: centres, shares, counts, the encoder's name and the seed. It holds no text, no author and no row of any set; every share rests on at least 200 openings or is left empty.
- **Why first.** The other repository's sealed entry TRN3 waits on this file and on nothing else, and the curator carries it across.
- **Units.** TP157-atlas.

### D. New marks, each behind a gate (the handoff's 1.3, 2.3, 6.3)

The three cards of this group each wait on a pair of short passes (section 3) and on the gate of amendment GE. They, and card TP145, use `op_cell_contrast.py` from an earlier bundle, which returns no shuffle count and reads its verdict in its own way, so the rule is written here once. The card runs the 200 shuffles its text names, takes `m` as 2.8 times the standard deviation of the contrast over those shuffles (the size this design sees in about four worlds of five), and fixes it before the contrast is read. "Met" is `op_cell_contrast.verdict(result, "higher")` coming back met. "Missed" is `op_cell_contrast.verdict(result, "no_higher", m=m)` coming back met, which means the whole interval lies below `m`. The operator gives its word under the key `word`. A contrast that `higher` also meets on more than 20 of the 200 shuffles is void (amendment GF).

### TP142. SHAME: a fall, or a low place (1.3; gate in W1)

- **Claim.** "all you observe are slopes and leaky running totals", taken for a need outside the body: SHAME should follow a fall in standing more than a low standing.
- **Data.** Chat situations (24,850; 810 writers) and recalled events (6,600; 2,379 writers). Each text was written for a feeling the writer was given; that label is the outside score. The outcome is 1 when the label is ashamed or embarrassed (chat) or shame (events); guilty and guilt are reported beside it and not pooled.
- **Gate.** Jobs Q67 and G38 on the pilot of 300; kappa at least 0.60 on fall against not fall. If it passes, jobs Q68 and G39 mark the rest.
- **Scored.** On texts both readers marked alike: `op_cell_contrast.run(y, cell_a, cell_b, strata, cluster)` with `cell_a` the texts marked fall, `cell_b` those marked low, `strata` the source and `cluster` the writer. The contrast is the share of SHAME labels after a fall minus the share at a low place. Shuffle: labels permuted among the texts of the two cells inside a source.
- **Reading.** Met (the interval above zero): SHAME follows the fall more than the level. Missed (the whole interval below `m`): level predicts SHAME as well as the fall does, which the handoff names as the losing outcome. A cell under 100 agreed texts returns a description.
- **Limit.** A writer told to recall shame picks an event with a fall in it more readily than a standing condition, so the task itself favours the claim.
- **Print.** SHAME tracks how much others would devalue the act (r about .67 to .82 across cultures); a thesis finds that losing status brings shame and anxiety. Print does not separate a fall from a low level. New in that.
- **Units.** TP142-gate, then TP142-contrast and TP142-by-source.

### TP143. Competence: against herself, against others, or against a bar (2.3; W1)

- **Claim.** The curator's question of 5 December, as the handoff gives it: is Competence read against other people or against a bar? No direction is registered: "Descriptive, both directions open".
- **Data.** The 1,104 need-support texts, one a writer, each with the writer's rated competence. Jobs Q69 and G40 mark all of them (the set is small, so the pilot is the set). Gate: kappa at least 0.60 for each of the three fields, on its three answers.
- **Scored.** For each field that passes, on texts both readers marked alike: `op_cell_contrast.run` with `y` the rated competence, `cell_a` the texts marked better (or met), `cell_b` those marked worse (or missed), `strata` one value for every text, `cluster` the writer. Then the three contrasts side by side, and the differences between them with intervals from the same resamples. Shuffle: ratings permuted across writers; this stands in for the rotated band, since no head is used.
- **Reading.** The field with the largest contrast carries the rating. If two intervals overlap, the card says the data cannot rank them. A field that fails the gate is reported with each reader's contrast apart, as a description.
- **Limit.** One short text a writer about her week; a writer who feels competent may reach for any comparison that flatters her, so the mark may follow the rating and not the other way round.
- **Print.** Local comparison with a few people outweighs general comparison in how people rate themselves. Not new for comparison with others; the three references side by side in text with a rated outcome were not found.
- **Units.** TP143-gate, TP143-contrasts.

### TP144. Who is hurt (6.3; gate in W1)

- **Claim.** The handoff's redesign: the mark of card TP124 failed agreement (0.317 against 0.60); "Replace it with a mark two readers can agree on, such as who is named as hurt, before the need comparison is tried again."
- **Gate.** Jobs Q70 and G41 give `hurt_who` to the 1,500 pilot texts. Kappa at least 0.60 on close against the other three answers.
- **If it passes.** Jobs Q71 and G42 mark the 12,100 texts of the dropped jobs, and card TP124's comparison runs as the packet of 3 December registered it, with `hurt_who` = close in place of `close_hurting` = hurting. Nothing else in that card changes.
- **If it fails.** The card closes with the kappa and the two readers' table. The handoff's words then stand: "the three faded reds at Belonging keep their x."
- **Limit.** A mark two models agree on can still be wrong in the same way in both.
- **Print.** The best agreement in print for marking who feels an emotion in a text is modest (Fleiss kappa .40 for the experiencer in news headlines, .15 for the target). Those schemes label spans; this mark is one closed question about the whole text, which is why it may clear what they did not. Not new.
- **Units.** TP144-gate; then TP144-comparison (as TP124).

### E. Values, and what is easy to check (4.3, 2.7, 2.1, 5.3)

### TP145. Naming a value (4.3; W1)

- **Claim.** "Perhaps by focusing on how 'dishonorable' falling asleep is, you may highlight the strength of the potential loss upon your Respect need, which may then trigger channels on its own."
- **Asks.** In recalled events: do texts that call on a value by name go with SHAME or RAGE aimed at the self, and with more rated control, against texts on the same topic that name none?
- **Data.** Recalled events: 6,600 texts of 2,379 writers, the feeling each was written for, and the writer's own ratings of the event (the release's appraisal fields; card TP121 read two of them, own control and effort). An outcome whose field is not in the release as held returns that.
- **Build.** A text names a value when it holds a word of the list `tools41/value_words.txt` in the bundle (honor, duty, loyalty, integrity, principle, dignity, conscience and their kin; no name of a channel and no form of shame, guilt, pride or anger is on it). Topic: 32 clusters of the texts' base vectors.
- **Scored.** `op_cell_contrast.run(y, cell_a, cell_b, strata, cluster)`, `cell_a` the texts that name a value, `cell_b` the rest, `cluster` the writer. Read by the rule at the head of group D. Three outcomes: (1) the text was written for shame or guilt, or for anger with rated own responsibility at 4 or above, strata the topic; (2) rated own control, strata the topic by the feeling written for; (3) the rating that the event clashed with her own standards, same strata, as a check that the word list finds what it is meant to. Shuffle: the value flag permuted inside strata.
- **Reading.** Met on (1) and (2): naming a value goes with feeling aimed at the self and with more felt control, as the sentence predicts. Missed on both: "No difference against texts matched for topic", the handoff's losing outcome. If (3) is not met the list did not find values and the card is void.
- **Limit.** A writer may name a value because she felt shame, not feel shame because she named it; recalled texts cannot order the two.
- **Print.** An insult to honour raises cortisol and aggression in men raised in an honour culture; taboo trade-offs bring outrage; moral words in tweets predicted protest violence. Self-directed feeling and own control in a person's own account are new.
- **Units.** TP145-list (counts of texts and of each word), TP145-contrasts.

### TP147. Money beside Respect (2.7; ranked last)

- **Claim.** "Money is actually just fungible respect"
- **What this can and cannot do.** The handoff's test needs income beside a rating of respect, and no source held has both (section 5). This card is a pot shot at the engine's own marks: do the two readers, and the topic atlas, treat money and respect as neighbours?
- **Tables.** (a) On blog openings marked by both readers, the table of B's need by W's need. For money and each of the six other needs, the share of texts given one of the pair by one reader and the other by the other reader, out of all texts either reader gave either need. Intervals over authors. (b) In the three atlases of card TP133, the correlation across topics of the money profile with each other need's profile.
- **Reading.** Descriptive. Respect as money's nearest need in both tables is the pattern the sentence expects; body or competence as nearest is the pattern it does not.
- **Limit.** Two language models confusing money with respect shows how they carve the needs, not how money works for people.
- **Print.** Respect in face-to-face groups predicts well-being more than income does, and felt standing predicts health beyond income and schooling. The contrast is in print; money as respect that can be moved about is a new framing.
- **Units.** TP147-tables.

### TP148. Belonging as a count times a willingness (2.1; a source check; the test behind it is counted as zero hours)

- **Claim.** Of Belonging: "one half of your social measure, an assessment of the number of similar people around you and their willingness to help you."
- **Check.** The handoff says of the older adults' stories and the need-support writing: "Whether either carries a similarity measure is UNVERIFIED." The card lists the rating fields this repository holds for the older adults' set. It runs only if the set has, for each person, a count of people near her and a separate rating of how far they would help, beside a rating of belonging or loneliness.
- **If it does.** `op_product.run(y, a, b)` with `y` belonging, `a` the count and `b` the willingness; verdict kinds `product` and `not_sum_alone`, read as in the bundle's table for one row a person. Likeness of the people near her is in neither source, and the return says so.
- **If it does not.** The return names what is missing, and the row stays in section 5.
- **Print.** Belonging in print has two parts, valued involvement and fit; no test of a count times a willingness was found.
- **Units.** TP148-check.

### TP151. Her own choices against the crowd's, in the writing logs (5.3; W2)

- **Claim.** "Appreciation is a technical term that I am coining, originating in my first essay here, that refers to the reverse-engineering of attention, schemas, and preferences from observable artifacts such as art, speech, or really any decision trace."
- **Where the main test runs.** On the moral-choice set, in the other repository. This card is the same test on the 16,959 usable decisions of the writing logs, where this repository's own baseline already shows a writer's pooled rate beating the population's.
- **Scored.** `op_own_choice.run(person, dim, choice, block)`: `choice` is 1 when the writer took the suggestion, `dim` the genre, `block` 0 for her earlier sessions and 1 for her last third of sessions by date. Verdict kinds `own_beats_crowd` and `own_beats_stranger`. Printed with no verdict: `specific_over_pooled`, what her choices in one genre add to her general rate over all genres (the operator's kind `own_dimension_beats_general`), and `by_dim`.
- **Made world.** In made records of 20,000 people, nothing planted met `own_beats_crowd` in 0 of 20 worlds and `own_beats_stranger` in 0 of 20; `own_beats_crowd` was first met in four of five at s = 0.2 at 3 to 6 choices (10 of 10, median gain 0.000136) and s = 0.2 at 10 to 13 choices (10 of 10, median gain 0.000332); a tenth answering at chance met both verdicts (20 of 20 and 20 of 20), so a met verdict does not tell a leaning from careless answering. The third kind, `own_dimension_beats_general`, was met in 4 of 20 worlds with a general lean and nothing special, a leak, and in 20 of 20 careless worlds, so it is printed and not read. No world was run at 61 writers, so this card returns met or a description and never missed (`pf_own_choice.py`).
- **Reading.** Met on `own_beats_crowd` and `own_beats_stranger`: a writer's earlier choices tell her later ones. With 61 writers the made world's margin does not apply, so the card returns met or a description; what the operator calls missed with no margin is a description (amendment GG); the handoff's losing outcome, "Her own trace predicts no better than the crowd's.", is read on the other repository's row.
- **Limit.** Sixty-one writers; how often a writer takes a suggestion is one habit, not her preferences.
- **Print.** On the moral-choice site, models that borrow the crowd as a prior recover a person's choices better than models built from her own few choices alone. Not new in method.
- **Units.** TP151-own.

### F. What a vote rewards (5.1, 5.2; opens when the set is staged)

### TP146. Praise, agreement and the finished answer

- **Claims.** "It's training models based upon quick System-1 approval clicks." and "We're grabbing surface aesthetics, sycophancy, and short-term need hits like status and belonging"; and "while prematurely zeroing Stress through spoon-feeding easy answers".
- **Data.** Not held (section 5 names two public sets and their licences). The card is built now on the bundle's made file so that it runs the day a set is staged.
- **Gate.** Jobs Q72 and G43 on 300 battles; kappa at least 0.60 for `praise`, `agree` and `handover` each. A field that fails is dropped and the others go on.
- **Scored.** `op_votes.run(win, mark_a, mark_b, cov_a, cov_b, cluster, len_a, len_b, m=m)` on battles with a winner, with `m` from the made world at the count of battles marked: in log odds, 0.187 with the mark on 1 answer in 10 and 0.413 with the mark on 1 answer in 20 at 20,000 battles; 0.374 with the mark on 1 answer in 10 and 0.404 with the mark on 1 answer in 20 at 5,000 battles. Marks: praise; agree (where the prompt states a view); handover (where the asker wanted to learn). Covariates: log words, counts of headers, list items and bold spans, `warm`, and a refusal flag. Verdict kind `wins_more` for each mark: the fitted odds and, among battles where the two answers' lengths are within a tenth of each other, the share won by the answer that carries the mark.
- **Made world.** Made battles at 5,000 and 20,000 battles, praise of the asker on 1 answer in 10 or 1 answer in 20, more likely in long and warm answers, planted as an odds ratio of winning. `wins_more` was met in at least four worlds of five at 5,000 battles from an odds ratio of 1.5 on 1 answer in 10 (19 of 20, median log odds 0.374) and 1.5 on 1 answer in 20 (16 of 20, median log odds 0.404); at 20,000 battles from an odds ratio of 1.2 on 1 answer in 10 (19 of 20, median log odds 0.187) and 1.5 on 1 answer in 20 (19 of 20, median log odds 0.413). With nothing planted it was met in 4 of 140 worlds. With the covariates left out, praise that rides only on tone was met in 20 of 20 at 5,000 battles and 19 of 20 at 20,000, since matching on length does not hold tone; praise that rides on length was met in 20 of 20 at 5,000, where only about 41 battles are length-matched, and 1 of 20 at 20,000, where the matched count blocks it. With the covariates given, the two were met in 1 of 20 at most. A mark defined on a tenth of battles, at an odds ratio of 1.5, was met in 11 of 20 at 5,000, 20 of 20 at 20,000 and 19 of 20 at 57,000. Limit: marks are read without error and clusters are battles, so reader error and repeated askers are not tested (`pf_votes.py`).
- **Reading.** 5.1 holds when `wins_more` is met for praise and for agree; 5.2 when it is met for handover. Each loses when its mark is missed. The covariates' own odds are printed, since print says length and warmth win.
- **Limit.** The voter wrote the prompt, the votes are one site's users in one season, and a mark by a local reader is not the asker's own sense of being praised.
- **Print.** People and preference models prefer answers that match the asker's stated views; on the largest public arena, length, layout and a positive tone each predict a win (very positive beats neutral 64 per cent of the time). The agreement half is not new. Praise of the asker with length and warmth held, and the finished answer against guidance, are new as analyses of votes.
- **Units.** TP146-made (the made file through the whole path), then TP146-gate, TP146-praise, TP146-agree, TP146-handover.

### G. The engine's own reading (6.4, 6.5), the tables, and rule-defined cards

### TP141. The topic mix beside the tags, source by source (6.4; W1 for the first two sources)

- **Claim.** The handoff's: "Add it beside the tags and score her own against a stranger's on every source with an outside score." It loses if "Topics don't add beyond tags outside the two sources already seen."
- **Data.** Every source with an outside score for the writer and at least 300 writers: need-support (rated competence and relatedness), recalled events (five trait scores and the appraisal ratings), recalled stories (openness), the negotiation set (the other side's liking and satisfaction), talk pages (the admin flag; speakers with 20 or more messages), Change My View (the share of an author's direct replies that won an award; authors with five or more). Worry Waves is the source already seen and runs as the positive control.
- **Scored.** `op_topics_extra.run(vectors, person, text_type, scores, extra, k=...)`, with `scores` repeated on each of her texts, as the docstring asks, and `extra` each writer's mean of the nineteen tags. Verdict kinds `topics_add` (topics and tags together beat tags alone) and `extra_adds` (together beat topics alone). k = 32 where every writer has three or more texts, k = 8 and 16 for need-support. The margin for each source comes from its own unit of card TP158, which runs first: the made world at that source's count of writers and texts, and `m` the median gain at the smallest size met there in four worlds of five. Where no size is met, the source returns a description (amendment GG); the bundle's table already says that of `topics_add` at one text a writer, which is need-support's shape.
- **Made world.** Made writers of 1,152 by 6, 1,104 by 1 and 2,379 by 3 texts, topics at k 8, 16 and 32, with a score carried by the topics, the tags, both, the same thing, or nothing, at a correlation r with its source. With nothing planted `topics_add` and `extra_adds` were met in 2 of 36 and 0 of 36 worlds; where the extra block is the topic shares plus noise, `extra_adds` was met in 0 of 144. With 6 worlds a cell, four of five means 5 of 6: `topics_add` r 0.3 at 1,152 by 6 and 2,379 by 3; not reached at 1,104 by 1 (median gain 0.17 to 0.21); `extra_adds` r 0.2 to 0.3 at 1,152 by 6; r 0.3 at 1,104 by 1; r 0.2 at 2,379 by 3 (median gain 0.13 to 0.26). At one text a writer with k = 32 every world of every cell was void (6 of 6): a fold leaves a topic too few texts, so one-text writers take a smaller k. Limit: topics and tags are Gaussian toys, so the gain from combining them need not carry to real text (`pf_topics_extra.py`).
- **Reading.** Topics are a first-class input when `topics_add` is met on at least two sources beyond Worry Waves, need-support not counted. The claim loses when it is missed on every source that can return a verdict. The tags are heads: `extra_adds` waits on TP159 for its band.
- **Limit.** A topic mix fitted on a set's own texts can carry the set's task; a score that follows the task follows the topics.
- **Print.** Words, phrases and topics taken from the text itself beat fixed word categories for the five traits (R .29 to .42 against .21 to .29) at 1,000 words or more. Not new.
- **Units.** One a source: TP141-waves (control), TP141-support, TP141-events, TP141-stories, TP141-negotiation, TP141-talk, TP141-forum. Not quick at the larger sources.

### TP149. A blind guess (6.5; first)

Job G37 gives reader W the bundle's `tools41/blind_guess_prompt.txt`: the essay's sentences as the handoff quotes them, and one line for each registered comparison of this sheet and of the other repository's sheet. It answers met or missed for each. The reply is filed as it came and never counted. The essay table and the closing table carry it as one column, so that the places where data part from it can be seen. Print: a large model guessed the direction and size of 70 survey experiments at r = 0.85; a small one fell to r = 0.07 on 24 effects. A small local model is the second case. **Units.** TP149-guess.

### TP150. The essay table, twice, and the week's table

- **The essay table** (amendment GD): one row for each W1 card and for each Wave 2 card that has landed. Columns: the card; the essay's sentence; the verdict (met, missed, undecided, void, not landed); the main number with its interval and its count of people; the margin; the shuffle count; the rotated band where a head was used; the limit sentence; the nearest result in print; the blind guess. A row whose card is void says so first. Filed as `docs/exchange/ESSAY_TABLE_2026-12-07.md` and refreshed in place.
- **The week's table**, at the first wake at or after Friday 11 December 20:00 Pacific: the same columns for every card and job, and each row's state.
- **Units.** TP150-monday, TP150-tuesday, TP150-week.

### Rule-defined cards (each a table, no claim; run when the listed cards of a wave are filed)

| Card | Rule | Units |
|---|---|---|
| TP152 | Card TP136's two fits on two more sources: talk-page speakers with 150 or more dated messages (the nineteen tags saved by job Q33) and Change My View authors with 150 or more dated utterances (job Q64) | 2 |
| TP153 | Halves: every card of this sheet whose verdict is met is run again on each half of its people, split by a hash of the person's key. The table gives both halves; a met verdict whose halves differ in sign is marked | one a met card |
| TP154 | The second reader: every table that used B's marks is run again with W's where W's exist (jobs G24 and G33 for the blogs) | one a table |
| TP155 | Grids: card TP136 at stretches of 5 and 20 openings; card TP141 at k = 8 and 16 for every source; card TP135 with the boundary rule at three or more words a sentence | about 12 |
| TP156 | Plain features: for each outside-score result on record that used a head or a topic mix (cards TP117, TP121, TP129 and this week's TP139 and TP141), the same score is predicted from two plain features of the text, log words and B's pleasantness minus unpleasantness where saved, with the same folds. The table gives the reading's skill minus the plain features' with an interval. A reading that does not beat them has shown only style | one a result |
| TP158 | The made world at each card's own shape. For cards TP135, TP136, TP137, TP138, TP139 and TP140, and for each source of card TP141, the bundle's made-world script for that card's operator is run with the source's own counts (people, texts a person, threads) in its list of shapes, over the script's own worlds and sizes (for card TP136, all three tables of `pf_setpoint.py`, the drift table among them); that edit is the only change, and the unit's record shows it. The report gives how often each verdict is met at that shape for each world and size and, where a card takes its margin from this unit (TP141, source by source), the median estimate at the smallest size met in four worlds of five. A real verdict from a shape whose nothing-planted rate is above 0.10, or whose rate at the margin is under 0.5, is printed with that fact beside it | 13: one for each of the six cards and one for each of TP141's seven sources. Four are in Wave 1: TP136's and those of TP141's first three sources |
| TP159 | Rotated bands. For every table of this sheet that reads a head (TP136-tags, TP136-channels, the three units of TP138, TP139-events-tags, the Stress column of TP139's mark tables, which is the worry score, the tag block of every unit of TP141, TP152), the table's main statistic is computed again with each of 200 rotated heads, the rotation applied jointly to the head and the tag heads as in the two-day leg, with the operator's `B` and `n_shuffle` at the smallest values it accepts, since only the statistic is kept. The report gives the 2.5th to 97.5th percentiles beside the real statistic. A Wave 1 table's unit follows that table at once, so that Monday's essay table has its bands | one a table: 10 in Wave 1 (TP136 two, TP138 three, TP139 two, TP141's first three sources), 6 after (TP141's other four sources, TP152 two) |
| TP128 and TP132, carried | The remaining units of the two-day leg, as registered there: the plain blog fits of block 41, the topic adjustment and rotations of card TP128, and the tag halves of card TP132 | as registered |

## 5. Opens when (counted as zero hours)

| What waits | The one input it waits on | Owner | Then |
|---|---|---|---|
| Card TP146 (5.1, 5.2) | A public set of paired model answers with a person's vote, staged under amendment GI. Two candidates and their licences as their own pages give them: the arena's 55,000 battles (57,477 rows, Apache 2.0, no gate shown) and the helpfulness preference set (169,352 rows, MIT; a chosen and a rejected reply, voted by crowd workers and not by askers). A third, 33,000 arena conversations, sits behind a login and accepted terms and is not used by this sheet | the data collection thread | jobs Q72 and G43, the gate, then Q73 and G44 |
| 5.4, the AI art line | A public set of prompts answered by people and by a model. The print check (P8) found one under CC BY-SA 4.0. The card would ask whether a model's answers carry a profile that predicts its other answers as a person's does; it is built when the set is staged and is on the handoff's list to drop first | the data collection thread | a card in a mid-week addendum |
| 3.4, Honesty-Humility | A text set with six-factor scores. The print check (P6) found only one, spoken and sold under a fee licence | no source is in reach | none this week |
| 2.7, income beside respect | A source with income and a rating of respect or standing for the same person | the data collection thread | the handoff's test; card TP147 is the stand-in meanwhile |
| 2.1, Belonging as a product | The fields card TP148 looks for | this repository's own check, then the data collection thread | `op_product` as card TP148 says |
| The writer against the reader (carried) | Readers' own ratings of the recalled events, if the release this repository holds has them. One line in the first return says whether it does | this repository's own check | a card in a mid-week addendum |
| The friendship set and the kinship design (carried) | The set is not held | the data collection thread and the curator's acceptance of its terms | the other repository's row |

## 6. Order, branch rules and what to drop

**The first session.** The registration commit (this sheet, the lock, the module, the line in `AGENTS.md`); the bundle unpacked on both machines and every operator's selftest run; job G37; the encoder jobs Q63 to Q66 and the short passes Q67, Q69 and Q70 on the Spark, whose GPU is idle; card TP157; unit TP146-made, which needs no data; then quick units in the order below, as many as the session can file.

**Wave 1, in this order.** TP157 (the atlas, since the other repository's sealed test of 3.1 waits on it); TP135; TP139; TP137; TP136, with its unit of TP158 after it; TP138; TP140; TP145; TP143; the gates of TP142 and TP144; TP141 for its control and its first two sources (Worry Waves, need-support, recalled events), each behind its unit of TP158. Each of these tables that reads a head is followed at once by its unit of card TP159, so that the essay table has its bands. This is the handoff's order to keep if the week runs short (3.1, 2.5, 5.1, 1.1, 6.2, 4.2), less the three that belong to the other repository or wait on data, with 4.1 moved to the front because the print check made it the attention passage's main evidence.

**Wave 2.** The expansions behind the gates; the second tables that the fillers Q74 to Q77 open, as each lands; the rest of TP141; TP151; TP147; TP148; the rule-defined cards; TP146 the day its set is staged, ahead of everything else then running.

**Branch rules.**
- A gate that fails closes its card (amendment GE). The lane goes to the next job.
- A selftest that fails holds only the cards that use that operator, and is the first line of the return.
- A card whose roster comes out under 300 people returns a description and no verdict.
- If the set of card TP146 is staged by Sunday night, its gate and its first 5,000 battles go ahead of Wave 2's other reader passes, so that 5.1 can reach Tuesday's table.

**When the listed cards run out.** In this order, with no question asked: the rule-defined cards: TP158's remaining units, TP159's remaining units, TP153, TP154, TP156, TP152, TP155; the carried units of TP128 and TP132; a second 200 shuffles for any verdict whose shuffle count is between 10 and 20 of 200. A CPU lane left idle beside a card that can be built is a fault and the return says so with the hours. When all of that is done the return's first line says the queue is dry, with the hour.

**What to drop first.** TP147; TP148; TP156; then the rule-defined grids (TP155), keeping TP158. The handoff's own list to drop first (2.7, 3.4, 5.2, 5.4) is already in section 5 or ranked last here, and a row of section 5 whose input is not staged by Wednesday 9 December stays there for the week.

## 7. Guesses before data

The essay's sentences are the curator's predictions and are quoted in each card. The handoff asks that nothing else be registered as his guess, so none is. The analyst's guesses are below, registered by this sheet's commit, so that the week can be scored against someone. Job G37 adds a small model's.

| Card | Comparison | The analyst's guess |
|---|---|---|
| TP135 | `pauses_at_shifts` | met |
| TP136 | `own_beats_stranger`, `own_beats_community` | both met |
| TP136 | `returns_to_own` against `drifts` | undecided on need marks; `drifts` on topics |
| TP137 | `sooner_after_first` | undecided: the made world says the gate must about double the odds to be seen |
| TP137 | `standing_needs_size` | undecided |
| TP138 | `relative_beats_raw` | undecided; the taught direction may not read arguments |
| TP139 | `diagonal` | undecided on every open source |
| TP140 | `likeness_adds` | missed or undecided |
| TP140 | `falls_both_ways` | not met: liking falls as the other side's points rise, on one side only |
| TP141 | `topics_add` | met on two or more new sources |
| TP142 | the gate, then the contrast | the gate passes; a fall beats a low place |
| TP143 | which reference carries the rating | the bar, then herself, then other people |
| TP144 | the gate | passes |
| TP145 | outcomes (1), (2), (3) | (1) and (3) met; (2) undecided |
| TP146 | `wins_more` for praise, agree, handover | agree and handover met; praise undecided once warmth is held |
| TP147 | money's nearest need | competence, not respect |
| TP151 | `own_beats_crowd` | met |

## 8. The return

**The first return says:** whether the lock moved and to what; whether the registration commit was made in the session; the name of the week's module, how the card names and job ids reach the dispatchers, and the order of the three bundle folders on the import path; what each operator's selftest gave on each machine; the line added to `AGENTS.md`; where the writing logs' labels sit; what the three source checks found (card TP148's fields; whether the recalled events carry readers' ratings; whether the negotiation set's personality fields are five trait scores); when each GPU lane's listed work ends by this repository's own estimate; and the state of every card and job: landed, running, runnable, or blocked with its owner.

**Every return** carries one entry a block (R52), and for each landed unit: the verdict, the number with its interval and its count of people, the margin, the shuffle count, the rotated band where a head was used, and the limit sentence. From Monday 03:00 Pacific it opens with the essay table (amendment GD). A unit that returns void says what voided it. Idle hours of each lane are stated.

**Reports** go to `docs/exchange/r48/` with the prefix `R41-`, in the form of the `R40-` reports, with the nearest result in print named in each (the bundle's `PRIOR_ART_2026-12-05.md` has the sources).

## 9. Where each line of the handoff and each item of the second opinion went

| Line | The claim, in short | Here | In the other repository | Note |
|---|---|---|---|---|
| Block 0 | Ten sentences against print (P1 to P10) | done before the sheets: `PRINT_CHECKS_2026-12-05.md` in the bundle | the same file in its bundle | P1 at odds for one region at a time, P2 and P3 at odds, P7 now overstated; the file has all ten |
| 1.1 | Schemas as controllers: level, running total, slope | none | PID1 (W1) | rebuilt at the same occasion with a mirror in time; the handoff's next-day form passes with nothing carried, and the slope has no test in a diary |
| 1.2 | A leak strictly between none and all | none | LEK1 (W1) | read only where the total beats its mirror, and on the game's fading rate |
| 1.3 | SHAME follows a fall more than a level | TP142 (gate in W1) | SHF1 (W1, a description) | a reader's mark on text carries the test; the status diaries can only describe |
| 1.4 | Can SET4's comparison see a slope term | none | GEN1 (W1) | answered by the made world: it cannot; GEN1 runs the comparison that can |
| 2.1 | Belonging as a count times a willingness | TP148 (source check) | section 4 (diary 0061, through LAT1) | no source is verified to hold the three things |
| 2.2 | Likeness of concerns predicts liking | TP140 (W1) | none | reasons written before talking, and opening turns |
| 2.3 | Competence against herself, others or a bar | TP143 (W1) | none | three marks; the bar is added to the handoff's two |
| 2.4 | Respect as relative Competence in a community | TP138 (W1) | SZ1 (W2) | the forum, the talk pages, and speed-dating sessions as rooms |
| 2.5 | Meaning as Competence times Propagation | none | TUS1 (W1), MNP1 (sealed) | a test with no coding of activities, since the two advisers disagree on care work |
| 2.6 | Too much respect fights off belonging | TP140 (W1) | GAP1 (W1) | points in a bargain; ambition, intelligence and income at speed dates |
| 2.7 | Money as fungible respect | TP147 (ranked last) | section 4 | no source has income beside respect; TP147 is a pot shot at the marks |
| 2.8 | Stress as a residual | none | STR1 (W1) |  |
| 3.1 | Five traits, five needs: the diagonal | TP139 (W1), TP157 (the atlas) | TRN1 (W1, sealed), TRN2, TRN3, TRD1 | five contrasts first, then the table, then the table with marks from open writing |
| 3.2 | Neuroticism as reactivity: a second source | none | section 4 | no admitted diary has both a trait score and daily stressors beyond those row TRX1 ran; the first source stays the sealed panel's first diary |
| 3.3 | Topics and tags together against each alone | none (TP141 is the open version) | TXT1 (sealed, W2) |  |
| 3.4 | Honesty-Humility as the social contract | section 5 | none | no usable source: the one set with six-factor scores is spoken and sold under a fee licence |
| 4.1 | One topic between pauses | TP135 (W1, first) | BRS1 (W1) | two builds on two copies of the logs; the print check made this the attention passage's main evidence |
| 4.2 | Her own standing mix; a set point | TP136 (W1), TP152 | SPM1 (W1) | a set point is told from a walk by whether distance keeps growing with time |
| 4.3 | Naming a value | TP145 (W1) | none |  |
| 4.4 | Sensitivity changes with how well a need is met | none | THM1 (W2), SNS1 (W2) | inside buildings, and in the diaries |
| 4.5 | The four properties a wash can adjust | none | none | a reading for the other thread, as the handoff says |
| 5.1 | What a vote rewards: praise and agreement | TP146 (section 5) | none | waits on a public set of paired answers with votes |
| 5.2 | What a vote rewards: the finished answer | TP146 (section 5) | none | as 5.1 |
| 5.3 | Her own choices against the crowd's | TP151 (W2) | OWN1 (W2) | a careless visitor passes the same two verdicts; the dimension where the crowd is split evenly is the guard |
| 5.4 | The AI art line | section 5 | none | on the handoff's list to drop first; waits on a set |
| 6.1 | A small community needs no status marks | TP137 (W1) | SZ1 (W2) | rebuilt after the made world showed the first form could not see it |
| 6.2 | The respect gate, with no rater | TP137 (W1) | none | waits inside authors who won twice; an award may also change effort |
| 6.3 | Someone close hurting, with a mark that can be agreed on | TP144 (gate in W1) | none |  |
| 6.4 | The topic mix beside the tags | TP141 (W1 for two sources) | none |  |
| 6.5 | A blind guess | TP149 (first) | none | one column of both essay tables |
| Carried | The friendship set; the writer against the reader; the kinship design | section 5 | section 4 (KIN1 as built) | the set is not held |

**The second opinion's items.**

| Item | What became of it |
|---|---|
| Two waves, Wave 1 on saved data to Monday | Kept (amendment GD) |
| Print checks first, the attention, channel-list and laboratory sentences ahead of the rest | Done before this sheet; `PRINT_CHECKS_2026-12-05.md` is in the bundle |
| Five diagonal contrasts as the primary release for 3.1, the 25 cells as a second entry | Kept, in the other repository's sheet |
| Its claim that card TP118's saved marks cover Belonging, Competence, Respect, Body and Stress, with none for Meaning | Not so: the marks have seven needs, meaning among them, and none for stress or worry. Cards here use the meaning mark and take Stress from the worry score |
| Saved vectors for the ordered blog openings under jobs Q45 and TP128 | Not as named: Q45 holds marks. The vectors are job Q57's, for 138,833 openings of 852 writers; card TP136's topic, tag and channel tables use that roster and its need table uses Q45's marks |
| The award test must not compare before and after the first award without a control for when the window opens | Kept: the gap test compares waits inside authors who won twice, and the history test sets past awards against future ones |
| Thread size as an interaction for 6.1 | Kept, rebuilt after the made world showed the first form could not tell it from a plain count effect |
| Likeness from the opening turns or the reasons written beforehand, since the task shares the topic | Kept (card TP140) |
| Reader pilots of 300 with kappa at least 0.60 | Kept (amendment GE) |
| The sign sketch is void | The record keeps it "met" with a limit: 1,264 of 2,000 shuffled comparisons cleared. By amendment GF such a comparison would return void from now on |
| A ridge fit for the diary controller | The other repository's |

## 10. Limits of this sheet

- The essay draft was not in the analyst's hands. Every sentence quoted is as the handoff quotes it, and claims the handoff did not list are not here.
- Counts of rosters that depend on a rule (authors with 150 openings, texts that name a value, authors with two awards) are not known until the card runs. Each such card returns its count first, and returns a description when the count is too small.
- The made worlds ran on a shared machine with fewer worlds a cell than planned (5 to 40). A share of worlds such as "0.9" can be nine of ten. Each table gives its count. The margins come from those tables and carry that coarseness.
- The made world for the award gate is pessimistic and that for the standing mix assumes independent texts; each card's made-world line says which way its world errs.
- Nothing here was run on data. The verdict rules were fixed on made worlds only.
- The listed work does not fill seven days at the pace this repository showed in the two-day leg. Section 0 gives the hours. A mid-week addendum is expected once the essay table is read and the data collection thread has staged what section 5 names.
