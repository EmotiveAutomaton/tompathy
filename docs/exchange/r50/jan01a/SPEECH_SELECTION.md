# How the speech directions were selected

January 1, 2027 · TP292. The workstation reconstructed 2,382,706 quarter seconds from the 23,197 signed recordings. Each complete interval combines its two 125 ms bins in proportion to their real frame counts. No new audio extraction. Each pooled file was read back and compared, then independently hashed before model fitting. The [pooling](../../../../scripts/r50_quarters.py) chain is `7b5bba9ba86969e66e36cf20374fefb3745443cc40f2e32c88508143b11d56aa`.

## Selection and checks

The [training code](../../../../scripts/r50_fit.py) uses five outer speaker or component folds. SUBESCO, CREMA-D and both RAVDESS sets cross the held group with two script halves. RAVDESS has only two scripts, so tuning and training actors differ on the one available training script. The test actors read the other script. Retain paired recordings in Hilton–Moser as units. These pairs cannot establish speaker independence beyond the available keys.

For Seamless, the roster of 1,652 sides has **32 connected groups**. The packet's 27 is the count in the subset with first-person markings. Use all groups for discovery. Retain the narrower sets for analyses requiring those markings. TESS stays external. Whole-clip centering is offline. These arrays cannot qualify a streaming implementation.

Allocate up to 1,024 one-second draws among training groups and separately among tuning groups. Keep real trailing quarters and never link two nonconsecutive draws. Orthogonalize the lower representation to training upper-layer and formant variation, keep 20 residual dimensions and fit directions on the upper 30% of training motion radii. Inner selection uses ray and two-ray likelihood on new speakers. Every search has nine candidate counts, nine direction fits and one dictionary-free persistence diagnostic per count. Persistence supplies no directions for likelihood ranking.

All 55 training runs chose the upper endpoint of 18. This is a warning about sensitivity to model size. Freeze the grid and both fixed candidates. Verify every forecast address, operator choice and stored training transform before opening the outer comparison.

## Held comparison fixed before outer scoring

The primary uses the free selection. Repeat ten and thirteen on the identical observations as secondary comparisons. Use the [finite-rank rule](RANK_CONTROL.md) with 39 frozen matched worlds per reference per fold. Take observed minus the largest reference separately for each of three statistics. Compute within a trained chart, then average margins by tick count. Do not pool unaligned axes. For each of 2,000 cluster draws resample intact groups within the outer speaker folds. Reuse group multiplicities across script halves and counts. Recalculate nonlinear statistics and the reference maximum from group sums for every draw.

Use studio speech from SUBESCO, VIVAE, CREMA-D, RAVDESS speech and Hilton–Moser, and report each source separately. Song is a distinct sensitivity. Spontaneous speech must also pass. All six margins in each of the two main banks need positive lower limits. Use the largest of their directional p values in the five-position family. Show individual held likelihoods in a common 20-dimensional sphere at concentration 24, using the same 70/30 ray and chord masses as tuning. Neither predictive fit nor a geometry result names a channel.
