# TP287 · when does a quarter second become usable?

This supplements [the partner protocol](PARTNER.md) before the stranger control, the audit and the prospective comparison. It leaves the recorded eight-second extraction windows, labels, threshold and 200 seeds unchanged.

## A check at the boundary

The verified decoding inventory has 1,652 sides, including 481 first-person sides. All use 48 kHz. The extraction converts these to 16 kHz with a symmetric polyphase filter. Assigning an output sample to a time before a segment ends does not guarantee that every input sample used to compute it had arrived by then.

In a constructed two-second signal, changing only input sample 48,001 from zero to one changed output sample 15,991. Both counts start at zero. The first second would consequently reveal part of the next second. The effect matters even for the cheap acoustic control because the peak coordinate uses the entire frame.

## Forecast clock

Keep the recorded segment end for the partner label, transcript and duration matching. For the acoustic features use only complete quarter seconds ending at least **16 output samples (1 ms)** before that label clock. The margin covers the ten output samples of filter half-width with room for rounding. Apply it equally to speakers and donors before grouping or swapping. Keep the original overlap, censoring, short and recording-boundary exclusions. Record two further counts separately.

* A segment whose only complete interval is lost to the margin is excluded.
* A longer segment losing its last interval stays in the comparison, with the earlier end recorded.

For bidirectional states apply the [closed-context rule](SCRUB.md) to this stricter end. The offline geometry sample and [text targets](PROJECTION.md) have no prospective partner outcome and retain their original timing. Neither qualifies live behavior. The [constructed checks](../../../../scripts/check_r49_partner.py) exercise exact boundaries and changed future samples without any human recording.
