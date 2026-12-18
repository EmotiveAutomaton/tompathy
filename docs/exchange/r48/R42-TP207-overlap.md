# R42-TP207-overlap · Does strategy overlap explain the small-talk recall gap within negotiations?

**1. Question and prediction.** Does strategy overlap explain the small-talk recall gap within negotiations? Mixed strategies might explain some of the lower recall inside conversations.

**2. Source and size.** Class P. CaSiNo strategy annotations and existing G67 marks. 1,054 annotated positives in a panel of 396 dialogues. 0.345 seconds.

**3. Registered quantities.**

| Position | Labels | Positives | Recognised | Share at position | Recall |
| --- | --- | --- | --- | --- | --- |
| First or last | Only | 252 | 204 | 0.8630137 | 0.8095238 |
| First or last | Multiple | 40 | 25 | 0.1369863 | 0.625 |
| Interior | Only | 532 | 328 | 0.6981627 | 0.6165414 |
| Interior | Multiple | 230 | 94 | 0.3018373 | 0.4086957 |

**4. Verdict.** **exploratory.** Multiple strategies occurred on 13.70% of positives at the ends and 30.18% inside. The recall gap fell from .23044 [.17065, .28771] to .19896 [.13656, .25972] at the same mix. The change was −.03148 [−.05774, −.01066]. Most of the gap remained.

**5. Limit.** Only 40 positives at the ends carried multiple labels. Standardising label counts cannot isolate position as the cause. The .599223 agreement miss and closed confirmation remain. First or last ordinary turn minus interior. Hold the pooled shares at 784/1,054 single and 270/1,054 multiple. Draw whole dialogues 5,000 times with seed 2072. Paired percentile intervals cover 95%. No draw was undefined.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP207-overlap.json](../../../docs/exchange/r42/block-134/results/TP207-overlap.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [EXPLORATORY.md](../../../docs/exchange/r42/block-134/EXPLORATORY.md) · [w39_week42_r45_sensitivity.py](../../../scripts/w39_week42_r45_sensitivity.py) · [test_w39_week42_r45_sensitivity.py](../../../scripts/test_w39_week42_r45_sensitivity.py) · [w39_week42_r45_followup.py](../../../scripts/w39_week42_r45_followup.py) · [R42-TP207-dialogues.md](../../../docs/exchange/r48/R42-TP207-dialogues.md) · [Report builder](../../../scripts/r48_reports.py)
