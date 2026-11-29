# TP82 · Saved opening scores for the within-author comparison

Use the 372,842 opening occurrences in the original TP61 roster. Preserve repeated openings with their original writers. Verify Q20’s saved need and nine channel probabilities and Q21’s PRIDE supplement against the release manifests. Check all ten per-author channel means against the separately verified TP87 preparation. Store only private joined arrays, including the author index and 2,000 whole-author draws under the seed text `TP82:resamples:blog`.

The Q20 producer saved the sigmoid of each linear tag reading plus its fixed bias. Inverting the sigmoid recovers the linear scale at the precision of the saved probability. Standardizing each tag across opening occurrences cancels its constant bias. A saved probability at either endpoint cannot supply a finite linear score. The intake stops in that case.

Limit: Repeated openings contribute once per roster occurrence. The returned cells describe variation in what these writers wrote.
