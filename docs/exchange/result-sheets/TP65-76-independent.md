# Independent check of the recalled-story timing and openness tables

The two initial implementations shared statistical helpers. Rebuild every timing slope, rank correlation, interval, random-head reference and verdict from the saved inputs in a separate script. The order of the source rows, random seeds, writer draws and original definitions are fixed. Use the saved vector blocks from TP76, with their in-place manifest. Neither model inference nor further scoring of text is needed.

For timing, solve the paired normal equations anew in each writer resample after centering within stories. For openness, rebuild the writer means directly from the archived sentence probabilities and each head’s own encoder vectors. Use SciPy midranks, explicit author resampling and independently generated registered orientations. Compare every reported number to tolerance 0.001 and require identical verdicts. Preserve discrepancies in the return before interpreting either table.
