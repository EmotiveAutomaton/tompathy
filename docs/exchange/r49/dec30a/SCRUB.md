# TP287 · word and formant audit before speech scoring

The earlier change from .68 to .045 in CREMA-D measured how much more similar the representations looked across speakers when actors repeated the same sentence. A smaller gap means the sentence is harder to recognize that way. Even an encoder that discarded *all* emotion could shrink the gap. Here the checks on held speakers, sentences and listener votes address that ambiguity directly.

## Evidence and order

Use the signed workstation extraction and the verified artifact chain from the stranger calibration. Require both synthetic checks. A failed stranger check closes the partner arm. The studio comparisons are independent. Keep all recordings, joins, votes, fitted parameters and per-item scores on W. No GPU, new audio decoding, model download, adapter or serving change.

Only four representations are available before the empirical support check. The fifth (scrubbed cones plus the transcript encoder), full paired partner comparison and subsequent live claim remain separate. The reference text features in the first comparison are word counts, length and punctuation. They cannot replace the final transcript model or establish the primary effect.

## Common observations

Use complete 250 ms ticks only. Weight each pair of adjacent 125 ms means by the original WavLM frame counts. Verify order against the extraction signatures. The lowest four layers in the comparison are L2 to L5 and the upper four are L8 to L11. Compute mean lower and upper states and the mean F1–F3 on ticks with all three formants present. Fill missing formant summaries with medians learned on training clips. Report the number lacking a full triple. The movement score is the square root of mean within-clip variance across F1–F3, in Hz. At least two complete triples are needed to classify movement.

* **Raw.** Use the first 128 training principal directions of lower states plus the three formants.
* **Upper only.** Erase training cross-covariance with 32 upper directions from the same lower coordinates by an oblique projection using a Ledoit–Wolf covariance metric. Keep the three formants unchanged.
* **Full.** Erase the upper coordinates and F1–F3 together. Drop direct formant inputs. Require maximum training cross-covariance below 1e−6 in both erasures. This checks a fitted linear residual. It offers no guarantee against a nonlinear word decoder.
* **Innovation.** Subtract the clip or eligible segment mean from each frame. Retain root mean square motion and a signed first moment along normalized time (−1 to 1). Fit 128 training directions on the lower-layer motion and append six formant motion coordinates. This is an offline description. It never uses a full utterance as a live prefix.

Fit the same linear ridge model with penalty 10 and a free intercept on training-standardized features in each arm. Give each training speaker or connected component equal weight, scaled to the row count. For acted categories fit one-hot targets and score a fixed softmax of five times each fitted score. Do not optimize temperature on evaluation votes. Retain every fold forecast before resampling.

## Studio panels and transfer

* Split actors into five groups and scripts into two halves by descending clip count with registered seed ties. For every held speaker group, fit once per script half on other speakers. Score the same held clips once with their scripts represented and once with all their scripts excluded. Compare equal script counts and report actual training ranges. Report micro accuracy and log probability of the intended label, plus paired gains over raw with 2,000 whole-actor resamples of fixed forecasts.
* For CREMA-D use only voice responses explicitly marked `queryType=1` from `finishedResponses`. Join by clip stem. The tabulated file lacks an explicit channel. Assign each clip the mean log probability of its listeners’ votes and weight clips equally. The original listening stimulus was MP3. Only the stem joins it to the WAV. SUBESCO provides intended emotions without equivalent clip votes. Preserve its existing duplicate exclusions.
* Fit separately on each source's six shared emotions and transfer to the two TESS speakers, holding all 200 words external. Exclude pleasant surprise and the unmatched source surprise category. Resample words as groups. Never fit a direction, imputation or decision rule on TESS, or claim independent population coverage from its two voices.
* The formant companion uses only the stored joint-holdout forecasts. Compare upper-only minus full accuracy and log score above and at or below each training fold's median motion. Count unavailable clips separately. The comparison is descriptive.

## Partner timing

For the [registered behavioral endpoint](PARTNER.md), an offline WavLM context must have finished by the forecast boundary. Use only complete in-segment ticks whose entire eight-second attention block is past, including a shorter final context only when the final sample is already observed. Report all losses and component counts. On the identical retained rows and original component folds compare each audio arm to the word-count baseline. Clip the binary probabilities to [.01, .99] and resample components. The subset favors longer or conveniently timed segments. Its estimates cannot substitute for the full yoked comparison, causal streaming validation, or evidence about pitch or emotion in a partner's reply.

## Sources and limits

CREMA-D, Cao et al. (2014), [doi:10.1109/TAFFC.2014.2336244](https://doi.org/10.1109/TAFFC.2014.2336244), database under ODbL 1.0 and individual contents under DbCL 1.0. SUBESCO, Sultana et al., [Zenodo 4526477](https://zenodo.org/records/4526477), CC BY 4.0. TESS, Pichora-Fuller and Dupuis (2020), [Borealis](https://doi.org/10.5683/SP2/E8H2MF), CC BY-NC 4.0. Only aggregates can enter the report.

The archive receipt for TP287 has SHA-256 `48a641b3efd21a18b553783300352a5243020ccb4979d3ae9404c62c8c11a5ed`. EmoGator has an utterance projection without Engine waveform clearance. AMI has 288 official channels and 394 mirrored channels limited to Sounding Line, with mixed-release alignment unverified. CMU-MOSEI lacks an eligible aligned media release. Exclude those three paths. Do not substitute the utterance projection for temporal measurements.
