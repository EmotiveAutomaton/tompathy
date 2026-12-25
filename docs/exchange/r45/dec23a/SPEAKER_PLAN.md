# TP258-ext-speakers · Do repeated speakers explain the Wikipedia comparison?

Registered on December 24 from the [opening audit](../../r48/R45-TP258-wiki-audit.md) before examining any prediction or layer estimate from [the running comparison](WIKI_GRID.md). This exploratory sensitivity check addresses a specific limitation. Among 4,566 opening speaker keys, 652 occur in several folds. A classifier could recognize a recurrent speaker’s style.

## Fixed comparison

Use all 1,714 original matched pairs as a reference. Mark a pair isolated if every speaker in its four opening turns appears in no other pair in the roster. Count a key only once inside its pair. This excludes even speakers who appear in another pair of the same fold. The filter uses only the existing pair structure and speaker keys. Apply the filter before opening predictions. Require at least 11 pairs and 11 distinct opening speakers on each outcome in both the isolated set and its complement. Withhold the new estimates if either set lacks support.

Compare the mean held log likelihood per pair for linear versus plain, nonlinear versus plain and nonlinear versus linear at rank 38 and at full width. Compute differences on each prediction, average layers equally inside each encoder and then average the seven encoders equally. This averages scores without blending predictions or choosing a best layer. Check every all-pair mean against the parent within 1e-10. Validate the filter with repeated keys within and across artificial pairs. Check the sign of the scoring rule and an equal-logit negative control.

Show all six all-pair references and the corresponding estimates with 2,000 paired whole-pair resamples on isolated pairs. Report pointwise percentile intervals on the isolated estimates only. No significance test of subset differences. The original pair folds and fitted models stay fixed. If the comparison persists on isolated pairs, recurring opening keys cannot explain it entirely. If it attenuates, composition as well as repetition could explain the difference. Keys need not identify real people. Some speakers outside the openings can recur. The restriction cannot support a general claim about new authors.

## Execution

Run once on W CPU after the original 730-fold output passes its ordered archive check and the queued streaming benchmark gets its turn. Verify the original source, cohort order, labels archive, baseline and seven outputs by digest. Use no further training or encoder calls. No speaker keys, text, pair lists or individual predictions leave the machine. This description leaves the primary test, its Holm family and all gates unchanged. Estimated cost under two minutes with one counted worker and no additional allowance.
