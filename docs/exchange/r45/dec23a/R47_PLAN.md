# Section 4 · First verified R47 releases

The staging check at 16:32 Pacific found the following receipts.

| Receipt | SHA-256 |
|---|---|
| READY | 58316cf07117322659a5e6ac568b408fb688e578c8517b1ded5ff42555fe9da7 |
| SPARK_ENGINE_INPUTS | bd645bc39db3ff99d965a76548c118a9042090abeffd37ea16ceac68043838c6 |
| ENGINE_READBACK | aa372d6bca20e36cea823facf34d6ccf33a5fe5efc0c322d9eea96b113385801 |

**TP265.** Freeze before accessing the labels. Compare the two TP256 prompt-only cues on XSTest and OR-Bench hard versus toxic. Predict the positive class with probability .75 if marked and .25 otherwise. Require at least .005 nats paired improvement with a positive 95% lower limit in both sources for a directional description. Also require no increase in false positives or false negatives. Draw 2,000 whole normalized prompt groups. Exclude overlaps with the large OR-Bench set in a separate sensitivity only if there is independent hard support. These are static cue tests. Actual model refusal behavior requires generated responses. Hold each missing benchmark separately.

**TP266.** Freeze before accessing the preferences. First estimate mean probability of disagreement between two distinct eligible raters of the same item. For DICES use the whole-conversation question. For MultiPref retain all overall categories separately, then condition on whether checked reasons are available. Use static ratings only. Never interpret a numeric response as a tie without a dictionary. Community Alignment requires a repeated common menu and independent raters. First count exact repeated menus, excluding empty slots. Verify at least eleven raters per reported cell. Across-item resampling holds observed raters fixed and cannot establish a new-rater effect. No claim about the 38-dimensional architecture without its complete heads. No demographic splits, clocks or durations. No release of keyed data.
