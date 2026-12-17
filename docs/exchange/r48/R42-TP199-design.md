# R42-TP199-design · Could the actual combination of incoming message scores hide the opposing effects in the simulation?

**1. Question and prediction.** Could the actual combination of incoming message scores hide the opposing effects in the simulation? Exploratory. Hold five standardized readings, addressees, fixed halves, length and sender status in place. Simulate a reply with a recipient intercept, then add opposite effects of 0.1 per observed standard deviation on SADNESS and RAGE. Require both signs to repeat.

**2. Source and size.** Class P. Wikipedia Talk, ConvoKit, CC BY-SA 4.0. New simulated replies only. No change to the registered comparison. 75,258 capped edges and 18,460 addressees per panel. Measured time 1.854 minutes.

**3. Registered quantities.**

| Planted effect | Panels | Any crossing | Planted direction | Void fits | Simulation seconds |
| --- | --- | --- | --- | --- | --- |
| 0 | 100 | 0 | 0 | 0 | 91.13 |
| 0.1 | 20 | 20 | 20 | 0 | 18.183 |

**4. Verdict.** **exploratory.** The procedure recovered the intended pair in 20 of 20 panels, with no crossing in 100 null panels. This leaves the registered result at could not say.

**5. Limit.** This checks a specific additive model. Effects per observed standard deviation differ from the parent’s effects on separate noise terms. Weaker or differently shaped effects could remain undetected. The message scores cannot establish how the recipient felt. TP199-cal recovered all 20 planted pairs at 0.1. The real first half yielded no candidate. This check isolates sensitivity to the observed predictor distribution.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP199-design.json](../../../docs/exchange/r42/block-113/results/TP199-design.json) · [EMPIRICAL_CHECK.md](../../../docs/exchange/r42/block-113/EMPIRICAL_CHECK.md) · [w39_week42_design16.py](../../../scripts/w39_week42_design16.py) · [R42-TP199-confirm.md](../../../docs/exchange/r48/R42-TP199-confirm.md) · [Report builder](../../../scripts/r48_reports.py)
