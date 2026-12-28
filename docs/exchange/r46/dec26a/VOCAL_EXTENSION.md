# TP273 · How much acoustic variation remains within speakers?

This is the outcome-free part of the [archive extension](SOURCES.md) in Section 4. The [voice sensitivity check](ACOUSTIC_SCOPE.md) failed. Keep all ratings, intensity and category codes, demographics and outcome folds closed. This description carries no primary decision and cannot qualify a voice reader or a display. Run on the counted workstation CPU only, with no cutoff. Retain all features, numerical results and the report there. Only filing status can leave the workstation.

## Inputs and decisions made before extraction

* Recheck each promoted source against its receipt, manifest and file digest. Use the verified A2 v2 matrix once. Read only the 16 acoustic features and their names and opaque speaker tokens. Preserve counts of missing values by feature and omit incomplete rows for the geometry. There is no audio reconstruction or WavLM estimate for A2.
* For C3 and C3b, project only the fields needed to validate and group the recordings. Check the WAV member, SHA-256, channel count, frame count, rate and bit depth before scoring. Keep PCM16 only. Average stereo in floating point, reject invalid or silent signals and resample to 16 kHz. Keep all copies of identical PCM together. Extract once per identical recording. Omit every member of a repeated group from the descriptive statistic, even when one speaker made both copies.
* Use the offline model and reductions of TP270-extract. Persist all 13 hidden states as temporal mean, standard deviation and second-half minus first-half. Use contiguous chunks of at most eight seconds. Pad only chunks shorter than 800 samples. Bind each artifact to the PCM, feature code and frozen weights. Keep the original archives intact. No time inference from repetition or take numbers.

## Descriptive statistic

For each source separately, retain speakers with at least two usable recordings. Center the observations on each speaker’s own mean, then average within-speaker population covariances with equal weight per speaker. For A2, use the correlation matrix derived from this covariance, since units vary. Drop and count zero-variance coordinates. For C3 and C3b use the covariance of the 768 temporal means at each layer in its native units. Retain every layer. No layer selection.

Report the squared trace divided by the sum of squared matrix entries. The result equals one for a single direction and rises when variation spreads across independent directions. Report support, omissions and the effective dimension separately. Do not rank sources, pool speakers or interpret this measure as a count of emotions. There is no population test. Require constructed checks for one direction, equal axes, speaker weighting, invalid audio, duplicate handling and artifact reuse. Verify the entire ordered artifact chain and the worker’s exit and both releases before filing.

C3 uses VIVAE by Holz, Larrouy-Maestri and Poeppel (2022), [Zenodo 4066235](https://doi.org/10.5281/zenodo.4066235), CC BY-NC 4.0. C3b uses SUBESCO by Sultana et al., [Zenodo 4526477](https://doi.org/10.5281/zenodo.4526477), CC BY 4.0. The transformations above are local research adaptations.
