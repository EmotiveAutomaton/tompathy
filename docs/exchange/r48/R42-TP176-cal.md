# R42-TP176-cal · What effects could the writer versus five-reader comparison detect?

**1. Question and prediction.** What effects could the writer versus five-reader comparison detect? Run the supplied lead and add calibrations at the source size and model agreement. Compare one synthetic rating with the mean of five independent ratings of the same latent outcome in twenty paired simulations.

**2. Source and size.** Class P. Constructed event panels with the size and agreement bound from the Crowd-enVENT validation sample. 1,200 writers with one event each. Model-reader agreement .933757. The lead table has 20 worlds per cell. The add table has 100 per null cell and 20 per planted cell.

**3. Registered quantities.**

| Calibrated quantity | Value |
| --- | --- |
| Ordinary lead | 0.064313 |
| Noise-corrected lead | 0.056436 |
| Added skill | 0.054740 |
| Smallest planted add recovered | 0.072268 |
| Constructed five-reader mean minus one rating, adds | -0.00210662 |
| Constructed five-reader mean minus one rating, lead | -0.004399993 |
| Constructed five-reader mean minus one rating, lead_corrected | -0.005451542 |

**4. Verdict.** **calibration complete.** The ordinary and corrected lead margins were .064313 and .056436. The add margin was .054740. The smallest recovered planted add was .072268, at a planted coefficient of .3.

**5. Limit.** The one- and five-rating reliabilities, .40694 and .77431, are constructed under independent, equal-variance rating errors. Writer repeat reliability is unmeasured. These numbers cannot tell whether the model predicts the writer or outside readers. Both simulations kept the supplied .3 and .2 pleasantness and length weights. The median corrected lead for five ratings minus one was −.005452 in the paired worlds with no writer-specific signal.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP176-cal.json](../../../docs/exchange/r42/block-34/results/TP176-cal.json) · [w39_week42_topup_writer_cal.py](../../../scripts/w39_week42_topup_writer_cal.py) · [R42-TP176-bind.md](../../../docs/exchange/r48/R42-TP176-bind.md) · [TP176-cal-lead.csv](../../../docs/exchange/r42/block-34/tables/TP176-cal-lead.csv) · [TP176-cal-adds.csv](../../../docs/exchange/r42/block-34/tables/TP176-cal-adds.csv) · [TP176-cal-target-noise.csv](../../../docs/exchange/r42/block-34/tables/TP176-cal-target-noise.csv) · [Report builder](../../../scripts/r48_reports.py)
