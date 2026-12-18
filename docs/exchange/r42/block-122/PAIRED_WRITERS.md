# TP193-drift-paired · December 17 exploratory registration

The parent TP193-drift found lower early versus late repeatability than alternating repeatability on 18 of 19 tags. Would the median gap remain negative under writer resampling? Similar tags on the same people cannot be treated as separate samples.

Use the same 852 writers and original fixed prefix. Reconstruct only the four within-writer correlations from held scores. Require the resulting 19 point differences to agree with the filed parent within 1e-10. Make 2,000 whole-writer bootstrap draws, seed zero. Each draw uses identical writer multiplicities for every tag and partition. Report the percentile interval of the median signed gap and the distribution of counts below zero. For each tag report its pointwise interval and an exploratory simultaneous band using the 95th percentile of the largest absolute centered bootstrap error across tags. No new decision or causal interpretation. Undefined draws are counted and excluded jointly.

One extra Spark CPU unit under the existing lock, estimated under one minute. No reader work, new sources or individual export. Another descriptive split on these same writers would add little. Independent measures of the writers’ own feelings would address a different question.
