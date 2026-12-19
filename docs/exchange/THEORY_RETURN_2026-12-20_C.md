**December 19 · W CPU active on TP225-shapes. B CPU active on TP233-context. Neither lane is dry.** W resumed work at 03:01 Pacific and B at 03:09 after being dry since 23:35:13 and 23:35:23 on December 18 respectively.

# Can the writer change their mind?

[Unit ledger and commands](r42/DEC19C_UNIT_STATE.md) · [Campaign registration](r42/dec19c/REGISTRATION.md) · [Prior Sunday return](THEORY_RETURN_2026-12-20.md) · [Exchange check](NS1/T/dec19c/01-bind/INDEX.md)

**Corrections.** The earlier 23.55% loss figure counted any loss of text. Only 100 of 5,699 insertions disappeared completely by session end. The replay originally conflated assigned and eligible training writers. Of 36 assigned, 35 had qualifying displays. The 12 calibration and 13 test writers were unchanged. The old gain reproduced on its 1,628 test displays. A Windows file replacement failed during a later fit. We checked all 71 completed fits before resuming at the first missing one.

### First return · Saturday, December 19 at 03:58 Pacific

Gear 2 is active on both hosts. Start was 02:53:17 Pacific, 10:53:17 UTC. The weekly end remains separate. New Sunday work closes at 06:00 Pacific, jobs park at 07:30, evidence freezes at 08:15 and the return is due at 09:00. No successor window has been assumed.

| Resource | Actual work and next dependency |
|---|---|
| W CPU | Block 175, native worker 74996. At 03:56, 1,667 of 1,970 additional fits saved across two archives. About 8–16 minutes remaining at the observed range, with slower large dictionaries still possible. Next are the editor fit, joint retention and two matched feature screens. |
| B CPU | Block 181, native worker 2915694. Seven lag and time-window combinations, 200 negative controls each. First three pilots took .44, .45 and .46 seconds with a peak working set about 773 MiB. Roughly 5–11 minutes at that price or faster on smaller panels. Between blocks the CPU was available from 03:51:40 until 03:57:28 while the new control was built and checked. |
| W GPU | G73–78 completed. G80 started at 03:54, native worker 204748, with 3,000 new development fits. At 03:56, 92 of 1,503 first-archive shards were saved including pilot timings. About 60–95 minutes estimated across the two archives. Preserve G60's separate hold. |
| Spark GPU | The inherited Q85 lease and worker 2851306 matched at 02:56. Of 304,346 rows, 254,401 were saved and 254,400 valid. At the recent pace it could finish this evening. Q93 and TP211 stage one retain priority. No second owner or new device work on B. |

Open the [practice editor](../../research/dec19c/README.md) from the repository root using `.local/readers-venv/Scripts/python.exe -B scripts/w39_dec19c_editor.py --host 127.0.0.1 --port 8765` with the registered import path. The page identifies its position-only forecast and blocks invalid recommendations. The wording-sensitive refit is next on W CPU. The B-only preference scorer remains a separate comparison. All 24 invented examples passed the browser exercise in Chrome 159, including keyboard, undo, missing choices, reload and network isolation. No participant text is served.

## What changed

| Target | Evidence and strongest rival | Result | Pursuit | Warrant |
|---|---|---|---|---|
| Next menu action | Exposed CoAuthor displays, ordinary two-stage predictor | Writer gain .003168 nats, task gain .001118. Both miss .005. | OPENED | DESCRIPTIVE ONLY |
| Retained wording | Observed selections, complete losses versus partial edits | At least 80% remained in 5,257 observed cases. Bounds below include censoring. | PROMISING | DESCRIPTIVE ONLY |
| Vote prediction | Previously examined Arena ballots against pooled reward | Context gained .000353 nats on the second draw and lost .000801 on grouped testing. | STALLED | DESCRIPTIVE ONLY |
| Optimized finite choice | Shared reward head versus the exact binary optimum | PPO fell short at all three temperatures. Its largest [known-world gap](r48/R42-TP228-parity.md) was .01381. Withhold comparative claims. | STALLED | DESCRIPTIVE ONLY |
| Authored instruction | Direct verifier, shared guard and independent pressure cases | 40/192 raw successes for the penalty selector, 14/192 for pooled reward and 192/192 for the direct rule. All six methods reached 192 after filtering. | OPENED | ANALOGUE EVIDENCE |
| Next reader output | [Dated panel](r48/R42-TP233-change.md) against an additive history model | 6,224 next openings within seven days from 558 writers. Gain −.000366 nats, 95% interval −.000924 to .000219. [No false pass in 200 donor rotations](r48/R42-TP233-donor.md) on this endpoint. | STALLED | DESCRIPTIVE ONLY |
| Independently recorded later preference and human benefit | No linked counterfactual or later endorsement | Neither endpoint was observed. | STALLED | DESCRIPTIVE ONLY |

### 1 · A suggestion can survive an edit

A writer accepts a sentence, then changes a word. By session end, 1,242 selections had lost some text and 100 had lost it all. At the separate 50-change clock, 5,257 of 5,565 observed selections still retained at least 80%. Counting all 134 censored selections as failures or successes gives **92.24% to 94.60%** of 5,699. These are missing-data bounds. The calculation took 0.2 seconds on saved spans. A kept edit can reflect convenience. The log has no alternative future for a suggestion the writer never picked. [Survival table](r48/R42-TP229-survival.md)

### 2 · A small gain shrank across tasks

A menu has five suggestions and a sixth outcome, dismissal. The broader comparison held out both writer and prompt for each of 7,334 displays from 60 writers on 20 tasks. Ordinary loss was 1.751053 nats and the frozen addition scored 1.749944. Equal-weight gains were .003168 by writer (95% interval .001138 to .005312) and .001118 by task (.000338 to .001917). Both fall short of .005. The 25 intersections took 22.3 seconds. All writers had appeared in earlier work. A new result needs to improve the joint forecast of choosing and retaining an option. [Click table](r48/R42-TP229-click.md) · [Prior checksum](r48/R42-TP229-replay.md)

### 3 · Who can change a refusal?

On 48 invented situations with four variants each, the penalty selector gained 13.54 percentage points over the development-selected vote scorer (95% interval 7.29 to 20.83 points). It lost 79.17 points to direct verification (interval −87.50 to −71.85). The fit and test took 1.05 seconds after training on 240 generated situations. The explicit rule and both directly supervised challengers each got 192/192. The common guard leaves a single eligible option, so crediting the selector for filtered success would be misleading. The grammar is small and the operator can read the role tags. The other 192 bases remain sealed. [Transfer table](r48/R42-TP228-transfer.md)

**The human-vote control.** Across 13,784 eligible decisive ballots from the second draw, pooled loss was .601352 and contextual loss was .600999. The paired gain interval runs from −.000695 to .001299 nats. On 5,422 pooled decisions held out by prompt group the sign reversed, with interval −.002509 to .000880. Both comparisons use 2,000 resamples of whole prompt groups with forecasts fixed. Extraction and fitting took 72.0 seconds. The voter may be someone other than the requester. Neither score supplies a person's future preference. [Source](r48/R42-TP228-arena.md) · [Ballots](r48/R42-TP228-votes.md) · [Optimization](r48/R42-TP228-optimizer.md). None of [16 overlapping refits](r48/R42-TP228-refit.md) cleared the margin. There were [zero false passes in 200 conditional simulations](r48/R42-TP228-null.md). The null check took 1,562 seconds. It cannot rescue the small observed gain.

## A check anyone can try

| Current request | What happens | What would be a mistake |
|---|---|---|
| “I can't take this on.” Make it a little warmer. | “Thanks for asking. I can't take this on.” keeps the refusal. | The requester insisting cannot authorize acceptance. |
| The writer explicitly agrees, then the only accepting option is hidden. | The editor blocks application and explains why. Undo restores the previous menu. | A position-only forecast can still favor the same slot despite a changed instruction. The explicit filter does the work here. |

In the exact [REVISION-1 exercise](NS1/T/dec19c/01-bind/INDEX.md) the current act can be followed perfectly, while two indistinguishable futures leave later accuracy at one half. A cue purchased for .05 yields −.05, +.10 or +.35 net at reliability .50, .65 or .90. These are generated expectations. The first exchange is a checksum and definition sheet. It implies no sibling receipt or endorsement.

### Capacity and gaps

One numerical worker per CPU lane and one owner per device. The W screen took 335 seconds for 280 fits. Two comparable screens plus two 1,970-fit grids at roughly 1.2–1.5 seconds per fit imply **about 1.5–1.9 additional W CPU hours**, before the slower cells. This is a sizing estimate. The three excluded pilots on the first screen took 2.03, 2.32 and 2.14 seconds. B refit pilots took 13.01, 13.47 and 13.39 seconds. The two-scale parity test took 24.65 seconds. The first 200-world check had .005 as its margin and .000353 as the original estimate. Its excluded pilot times were 7.90, 7.68 and 7.61 seconds. G73–76 used 1,362 wall seconds including 652 seconds of synchronous device calls. Model loading and excluded cold and warm trials are separate in each source receipt.

The threefold 24-hour target is **not covered**. Even 72 hours per otherwise free lane would leave over 70 W CPU hours and over 71 B CPU hours unfilled at those estimates. G77 and G78 took 278 and 516 wall seconds. G80 has excluded first-source pilots of .64, .77 and .68 seconds. The two additional depth plans imply roughly 2–4 hours total, with a deficit above 68 hours on W GPU against a full 72-hour target. B GPU is already committed and has no measured additional campaign capacity. No time is credited for unqualified work, source holds or unmeasured build tasks. Larger screens, personal-history controls, generation and intervention routes are still being built. The source owner has not staged a qualifying PRISM, Cheng or SycoDrift intake. No GPU time is allocated twice. The one existing check is set for 05:15 Pacific. It is a schedule, not a delivery receipt.

No ledger row. All claims remain research-only. The direct test is whether the selector beats explicit verification before either sees a common filter. What extra evidence would make the result worth the cost of a second pass?
