# R42-TP160-coso · Do CoSoWELL narratives readings beat length and pleasantness on outside ratings?

**1. Question and prediction.** Do CoSoWELL narratives readings beat length and pleasantness on outside ratings? Preserve the parent’s held-out forecasts and folds. Apply the supplied word, length replay and null-world guards. A kept word requires a positive corrected interval.

**2. Source and size.** Class P. Cosowell narratives. 1,506 writers and 8,832 narratives. Contact, network and loneliness were available for 1,261, 1,259 and 1,260 writers respectively.

**3. Registered quantities.**

| Quantity | Mean | Lower 95% | Upper 95% | Passes / 200 shuffles |
| --- | --- | --- | --- | --- |
| lead | 0.03197119 | -0.01564541 | 0.06894005 | 0 |
| lead_corrected | 0.03101671 | -0.01677168 | 0.06821489 | 0 |
| adds | 0.04301064 | 0.02001035 | 0.05994407 | 1 |

**4. Verdict.** **undecided.** The corrected mean lead was 0.03102 (95% interval -0.01677 to 0.06821). The uncorrected lead was 0.03197 (95% interval -0.01565 to 0.06894). The lead and corrected-lead controls passed on 0/200 and 0/200 shuffles. Source margins from TP160-cal-coso were 0.059753 and 0.055957. The length-only replay lead was 0.08473 (95% interval 0.05316 to 0.12116). At the registered margin its verdict was void (met on 44 of 200 shuffles). With squared features and their product, the lead was 0.03423 (95% interval -0.01028 to 0.06994). The corrected interval includes zero and the calibrated corrected size. This source contributes an undecided word to the five-source table.

**5. Limit.** Writer intervals use 2,000 whole-person resamples of fixed forecasts. The correction assumes independent reader errors. Negative skills enter paired leads at zero; the replay table shows where earlier estimates used negative skills. The earlier length or plain-feature comparison is printed beside the replay for every panel and outcome.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP160-coso.json](../../../docs/exchange/r42/block-06/results/TP160-coso.json) · [w39_week42_lead.py](../../../scripts/w39_week42_lead.py) · [w39_week42_forecasts.py](../../../scripts/w39_week42_forecasts.py) · [TP160-coso-panels.csv](../../../docs/exchange/r42/block-06/tables/TP160-coso-panels.csv) · [TP160-coso-scores.csv](../../../docs/exchange/r42/block-06/tables/TP160-coso-scores.csv) · [TP160-coso-replay.csv](../../../docs/exchange/r42/block-06/tables/TP160-coso-replay.csv) · [TP160-coso-calibration.csv](../../../docs/exchange/r42/block-06/tables/TP160-coso-calibration.csv) · [Report builder](../../../scripts/r48_reports.py)
