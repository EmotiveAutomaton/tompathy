# December 18 · exploratory follow-ups on saved readings

The owner requested follow-ups after seeing the December 18 results. The four comparisons below are exploratory. They use the workstation CPU in Gear 1, one thread, one process at a time, under the existing counted dispatcher, stops and deadline. The GPU stays reserved. No change to ordinary allowances, no new reader calls, no data transfer and no access to respondent attributes. The results add no new admission or ledger claim. The failed gates stand exactly as filed.

## TP207-dialogues · How sensitive is the near miss?

[TP207-confirm](../../r48/R42-TP207-confirm.md) measured κ = .599222640 against .60. On the same 4,615 labelled ordinary CaSiNo turns in 396 dialogues, reconstruct true positive, false positive, false negative and true negative counts relative to the annotations. Estimate κ and positive precision and recall. Use 5,000 whole-dialogue bootstrap draws with seed 207, reporting percentile intervals conditional on saved codes. Summarise the range and count at or above .60 across all single-dialogue deletions. Break out first and last ordinary turns of each dialogue together versus the interior as a descriptive check on greetings and farewells. A boundary effect would caution against generalising to the middle of a negotiation. The unlabelled confirmation stays closed. Budget two CPU minutes.

## TP209-missing · How much could unanswered requests matter?

[TP209-cal](../../r48/R42-TP209-cal.md) measured κ = .382604 on 581 of 600 requests. Use the aggregate margins and κ alone to recover the unique integer agreement table. Enumerate all four-cell allocations of the 19 excluded pairs, even allowing both labels to vary. Report the minimum and maximum κ and the observed class-specific agreement. This gives an outer bound without choosing missing labels. No contrast rows or votes enter. Budget one CPU minute.

## TP202-style · Does the sadness reading track general scale use?

[TP202-sadness-second](../../r48/R42-TP202-sadness-second.md) found the only replicated positive intensity contrast. Within ISEAR select one valid sadness report and all six other distinct, valid intensity responses per person. Use the original standardised ten-channel contrast and the own reading separately. Compare partial Spearman links with sadness intensity holding log length, then also holding the mean intensity code on the other six reports. Report the paired change and the link with that other-report mean holding length. Estimate four quantities on the same complete people and in the two original respondent halves. Use 2,000 paired whole-person draws with seed 202, reranking and refitting each time, and percentile intervals. A persistent adjusted link would reduce concern about a shared rating tendency. The other ratings can reflect genuine differences in events too. No claim of causation. Budget four CPU minutes.

## TP206-held · Does the second dimension help on new respondents?

[TP206-fits](../../r48/R42-TP206-fits.md) favoured two free dimensions on an already observed table. Use the same six non-joy feelings and five positive coping codes, recovering the published counts exactly before fitting. Train on each fixed TP168 respondent half and predict the other. Reuse the TP206 solver for independence, one and two free dimensions and two and three fixed norms. Include a direct conditional table with half a count per cell as the flexible reference. Report mean negative log probability per valid answer and paired savings of the two-dimensional model over each alternative. Primary comparison is one versus two free dimensions, with both held halves shown. Pool the held predictions and use 2,000 whole-person draws within test halves with seed 206 for percentile intervals on paired savings. Positive savings favour two dimensions. Improvement over one dimension with a remaining loss to the flexible table would indicate useful but incomplete compression. These are fixed-prediction intervals, with no fresh population or causal interpretation. Budget five CPU minutes.

## Checks and stopping

Check constructed confusion matrices and clustered deletion, exhaustive binary completions, a pure scale-use signal and a sadness-specific signal, plus known two-dimensional probabilities, held splits and scoring direction. Confirm the unchanged input and parent pins. Run only the registered units and retain failed checks. There is no search for a passing slice. More work would need independent evidence or a distinct explanation.
