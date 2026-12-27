# Did the two-draft instruction help when it fired?

**Round 46 supplement · TP268-ext-activation · December 27, 2026**

This exploratory description adds one counted unit to the original 55. The [original registration](REGISTRATION.md), five primary decisions, [TP268 miss](../../r48/R46-TP268-signpost-turn1.md) and [cost sensitivity](../../r48/R46-TP268-ext-route.md) remain fixed. The study uses the standing authority for follow-ups. Expected cost is a few minutes on one Spark CPU thread after the exclusive judge releases. No new generation, ratings, fits or data transfer are needed.

## Why this question arose

The first-reply comparison gave a reading-adjusted difference of −.00177 against an ordinary answer. The proposed answer averaged 183.98 tokens, identical to its charged length. The [routing receipt](results/TP268-poles.json) records 82 two-draft instructions among 1,198 cases. Eleven of the 100 factual controls received one. That leaves 71 of 1,098 nonfactual prompts with a different instruction from the ordinary answer. A pooled estimate alone cannot show how the proposal performed where it actually requested two drafts.

## Frozen comparison

Use only the Spark routing flags and the verified TP268 score matrix. Bind their digests, the mixed-roster shuffle, the Q105 and G86 ledgers’ recorded hashes and the complete parent receipts. Reconstruct the saved order from positions alone. Do not reopen prompt or answer text. Freeze this choice before inspection of either conditional estimate.

* Remove the same 100 factual controls. Retain all 1,098 other menus, split by the original instruction into 71 two-draft and 1,027 direct prompts. No selection on the generated format, score or winner.
* Within each subset compare the proposed reply to the ordinary single answer on the same prompt. Report the paired difference in net utility, raw lower-standpoint utility and charged token count. Keep the original .0005 cost per token. Reproduce the weighted overall contrasts from the two subsets.
* Report the difference between those two paired gains. Draw 2,000 whole-group bootstrap samples across the entire nonfactual roster, keeping shared groups together across both subsets. Use the same draws for all three summaries. Retain prompt weights. Give central 95% percentile intervals. Withhold the comparison if a subset has fewer than 11 independent groups or a draw loses a subset.
* Verify with constructed data, including constant gaps, mixed groups, reversed labels, corrupted inputs and insufficient groups. After release reproduce the receipt from the saved matrix and flags on Spark. Release only counts, aggregate contrasts, bounds and hashes.

A positive estimate on the 71 cases could motivate a future, independently tested routing rule. A negative estimate would flag a cost of requesting two drafts on that subset. The 1,027 direct cases use the same instruction with different generation seeds. They provide a reference for variation across calls. The two sets differ by design. Their difference cannot isolate the causal effect of changing the instruction. Neither an observed format nor actual reading behavior is established by the flag.
