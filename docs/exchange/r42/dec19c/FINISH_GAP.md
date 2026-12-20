# TP228-finish-gap · does the mix of marks explain the length difference?

Exploratory follow-up to [TP228-completion](../../r48/R42-TP228-completion.md), registered before opening the new breakdown. Adding the finished mark, its missing indicator and their interactions saved about .05 nats on shorter pairs. The estimated gain was slightly negative on longer pairs. If short pairs more often get opposite marks, the two forecasts may differ more on those pairs even without any length effect within a mark group.

Use the same decisive, distinct Arena ballots, once per conversation. Retain the two overlapping splits separately. Use only the saved answer differences, group codes, outcomes and frozen full and reduced predictions on Spark. Reproduce the parent losses and counts in each length group before proceeding. No new reader pass or refit.

* Short means both answers have at most 2,048 characters. Long means either one exceeds that length. In each group measure reduced minus full mean log loss, in nats. Pair each short estimate with the corresponding long estimate and report short minus long.
* First include all ballots. Then limit to pairs with both marks present. Finally separate those with matching and opposing marks. Compare the two lengths with equal weight on matching and opposing marks. The equal mix is a diagnostic target population, independent of the observed prevalence. It is available only if both component comparisons have at least 11 prompt groups on each side.
* Use 2,000 whole-prompt bootstrap resamples within each split, seed 19228197. Use the same draw of prompt groups for both lengths and both mark groups. Report percentile intervals. Withhold an interval if any required resample cell is empty. Suppress a comparison with fewer than 11 prompt groups on either side.

A smaller difference at equal mix would be consistent with composition contributing. A persistent difference could reflect the contents of the answers or which models produced them. Neither pattern identifies a causal length effect. No new pass threshold, promotion or change to the original test. The two splits share observations.

Run first in the next Spark CPU block after the first four [tie comparisons](TIES.md). Allow 600 seconds within the existing clock for reading cached arrays, grouping, resampling and verification. There is no increase in workers or device use. [Operator and fixture](../../../../scripts/w39_dec19c_gap.py)
