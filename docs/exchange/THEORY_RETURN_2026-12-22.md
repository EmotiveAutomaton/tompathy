**TP236 missed. W CPU dry since 07:02 Pacific on December 22. Spark CPU dry since 00:55 Pacific on December 22. All eligible CPU work is filed. Job A continues on Spark and W’s GPU remains reserved.**

# Round 43 · December 22

[TP236](r48/R43-TP236-test.md) still rules out a reduction larger than about 0.085 standard deviations under the fitted comparison. The adjusted difference was +0.00816 RAGE units [−0.00964, +0.02547]. Writers choose whom to answer. The [three registered decisions and calibrations](THEORY_RETURN_2026-12-21.md#the-three-registered-results) stand. The reply comparison below is descriptive. The negotiation and formatting follow-ups are exploratory.

## Sentence length after an unpleasant reply

In the [newly rated sample](r48/R43-TP237-other-A.md), the same writer’s next message averaged **0.575 more words per sentence** after a reply rated unpleasant than after other replies. The 95% interval ran from **−0.029 to +1.203**. The direction agrees with the earlier estimates, but this sample alone is compatible with no difference.

| Replies used | Incidents | Writers | Adjusted difference in words per sentence | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| [Evaluation conversations](r48/R43-TP237-tempo.md) | 18,775 | 2,526 | +0.627 | +0.382 to +0.876 |
| [Other conversations, earlier ratings](r48/R43-TP237-other-early.md) | 10,114 | 1,613 | +0.682 | +0.353 to +1.039 |
| [Other conversations, job A](r48/R43-TP237-other-A.md) | 2,939 | 679 | +0.575 | −0.029 to +1.203 |

Each comparison uses the fixed sentence splitter and the same cutoff of 2 or below for pleasantness. It accounts for sentence length in the initial message and reply, and the log of elapsed hours. Intervals come from 2,000 whole-writer draws. The samples can share writers. The reader rated a reply’s text. The outcome measures sentence length, so the comparison cannot establish how fast people wrote or how they felt.

## Could each side improve an existing deal?

**A promising question for a live test is whether people want to trade one item for another after agreeing on a split.** In the assigned point system, if each person truthfully names a different favourite and each has something to give, exchanging those two items one for one helps both. This held across all 36 pairs of rankings and 64 possible starting allocations. The rule leaves a deal alone when no exchange is possible.

The [original mediator](r48/R43-TP241-mediator.md) used pre-offer text to propose a new split. It averaged 36.527 joint points against 37.931 on the 389 actual agreements. [Supplying both top choices](r48/R43-TP241-ask.md) correctly raised that proposal to 38.306. The paired gain over actual deals was +0.375 [0.208, 0.548]. At 90% accuracy per person it fell to +0.035 [−0.113, 0.189]. At 75% it was −0.478 [−0.630, −0.331].

That average hides losses. The [individual comparison](r48/R43-TP241-veto.md) measured each person's points against their own original deal before averaging the two seat assignments. A veto in the table means keeping the original deal if either person would lose points.

| Proposal | Someone loses before veto | Someone gains and neither loses | Mean extra joint points after veto |
| --- | ---: | ---: | ---: |
| Replace the deal using accurate top choices | 77.51% | 10.93% | +0.297 |
| Replace it using accurate choices and text | 77.38% | 10.80% | +0.306 |
| Swap using accurate top choices | Impossible under the rule | 13.62–17.74% | +0.360 to +0.519 |
| Swap using 90% accurate choices | 7.78–9.65% | 11.66–15.18% | +0.312 to +0.441 |
| Swap using top choices inferred from text | 22.88–32.90% | 5.40–6.68% | +0.129 to +0.175 |

The saved payoffs can fit more than one starting allocation. The ranges span **every compatible starting deal**. The [swap report](r48/R43-TP241-swap.md) gives separate 95% intervals for each endpoint using 2,000 paired dialogue resamples. Without a veto, swaps based on text alone cost 0.183 to 0.283 joint points on average. With full information, the [best possible reallocation](r48/R43-TP241-frontier.md) preserving both people's scores could add 0.923 points on average. Only 129 agreements allowed any such gain and 116 allowed gains for both.

Two safeguards matter for a live test.

- **Keep track of both people.** [Adding text to accurate top choices](r48/R43-TP241-incentives.md) lowered the smaller payoff by 0.503 [0.384, 0.620] after balancing seats. The extra joint gain was +0.080 [−0.045, 0.202].
- **Check the seat order.** For the replacement rule with answers alone, a false answer paid off in four of 36 constructed cases in the first seat and two in the second. It paid off in none when averaging the seats before comparing reports. With text, choosing the best change in hindsight gained 0.756 points per role. [Always naming the second or last item](r48/R43-TP241-fixed.md) lost points. These checks concern the replacement rule alone.

All negotiation calculations use the same assigned priorities and saved forecasts from the annotated CaSiNo dialogues. Nobody was asked to disclose a priority, veto a proposal or take a swap. A stronger test needs independently stated preferences and observed decisions on proposed exchanges.

## Do the recalled reports measure formatting?

In [ISEAR](r48/R43-TP243-second.md), the sentence splitter treated a line break as a boundary. [Among 1,810 reports](r48/R43-TP243-opening.md) of at least 20 words from 572 paired writers, every report had a second segment by word 20. [Joining lines with a space](r48/R43-TP243-lines.md) reduced that share to **52.32%** while preserving word totals. In Crowd-enVENT the share stayed at 43.33%.

On 4,381 ISEAR reports from 1,096 writers, the adjusted difference in words per sentence for anger or fear versus joy or sadness changed from −0.127 to +0.187. Both intervals include zero. The comparison of length by sentence position fell from 299 eligible writers to 36. Line breaks may be intentional, and the change in eligibility prevents attributing the entire shift to punctuation. The [separate punctuation estimates](r48/R43-TP243-ends.md) were withheld for insufficient paired support. They provide no estimate of zero. A useful independent check needs a source that distinguishes authored breaks from line wrapping.

## Coverage and checks

At 00:54:41 the reader had saved 31,141 of 158,929 rows, including 30,355 valid answers. Its identity, GPU lease, scripts, roster, protocol and pre-outage rows matched. The CPU study then froze the next available [progress boundary](r43/dec21a/QUEUE.md) at **31,181 of 73,288 replies** (42.55%). Of these, 30,393 had all eight fields (97.47%). The reader continued throughout. The two counts refer to different checkpoints.

The [aggregate receipt](r43/dec21a/results/TP237-other-A.json) matches the independently verified prefix, including the first hour and all 11,089 answers saved before the outage. Block B10 ran once in 8.98 seconds. Its worker exited and released its CPU lease at 00:55:42. The analysis used only the frozen sample. Reading later rows cannot change its estimate. A new test on different conversations would require a separate registration.

## Queue accounting

Spark’s CPU was idle for 6.35 hours between B09 and B10. Progress is recorded every 20 rows, beginning at row 1. The first qualifying marker was row 20,001. Recorded call durations between the surrounding timed checkpoints place it between 21:18 and 21:22 Pacific on December 21. This leaves **3.56 to 3.62 hours of ready work beside an idle CPU** before B10 started at 00:55:33. Count that interval as a dispatch fault. The rest of the gap depended on the reader. No workstation work was ready.

W had exhausted its earlier work at 07:04 on December 21. The new exploratory request produced ten units in five successive W blocks. [Known-answer checks](r48/R43-TP241-243-check.md) recovered the top-item signal in 0, 8, 19 and 20 of 20 sets and the opening-break signal in 1, 16, 20 and 20 at planted fractions 0, .10, .25 and .50. No allowance changed.

| Block | Registered follow-up | Timed unit seconds | CPU released, Pacific |
| --- | --- | ---: | --- |
| W11 | [Controls, frontier, top answers, endings and openings](r43/dec21a/FOLLOWUPS_2026-12-22.md) | 2.993 | 06:46:35 |
| W12 | [Seat order, incentives and line breaks](r43/dec21a/SENSITIVITY_2026-12-22.md) | 2.418 | 06:49:27 |
| W13 | [Fixed reporting policies](r43/dec21a/DECLARATIONS_2026-12-22.md) | 0.123 | 06:53:59 |
| W14 | [Individual veto](r43/dec21a/VETO_2026-12-22.md) | 0.086 | 06:59:56 |
| W15 | [Equal exchanges](r43/dec21a/SWAP_2026-12-22.md) | 0.116 | 07:02:25 |

All five workers exited and released both locks. The 5.736 seconds cover the units only. Design, fixture checks, process startup and filing are separate. Each successive question arose during the preceding review. No GPU time or new reader answers went into these follow-ups.

The [row table](r43/dec21a/ROW_STATUS.md) has no eligible CPU unit left. The [previous return](THEORY_RETURN_2026-12-21.md) records the remaining calibration, source and sample limits. No failed gate was reopened. At 06:39:40 job A had saved **48,981 of 158,929**, including 47,770 valid answers. The running identity, lease and preserved prefix matched. At about 3,103 rows per hour between verified checkpoints, job A would finish around 18:06 Pacific on December 23. This estimate carries no cutoff. The final return and exchange await the full roster, verified release and receipt.
